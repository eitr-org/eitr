"""Exercise the real layout icons and keyboard picker with synthetic windows."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from layout_render import BAR, capture_path, copy_runtime, render, render_environment

FIXTURE = '''import QtQuick
import QtTest
import Quickshell
import "." as Bar
ShellRoot {
    id: fixture
    property bool light: false
    property color ink: light ? "#292521" : "#e4e5ef"
    property color paper: light ? "#fbf6ed" : "#191b25"
    property color accent: light ? "#92531e" : "#87b0ff"
    property string chosen: ""
    property bool cancelled: false
    FloatingWindow {
        id: window
        visible: true
        implicitWidth: 740; implicitHeight: 620
        Rectangle {
            id: scene
            anchors.fill: parent
            color: Qt.tint(fixture.paper, Qt.alpha(fixture.accent, 0.14))
            Bar.SnapBar {
                id: strip
                anchors.horizontalCenter: parent.horizontalCenter
                y: 24; width: 492; height: 76
                foreground: fixture.ink; background: fixture.paper; accent: fixture.accent
                icons: ICONS
                layout: 5; zone: 2
            }
            Bar.SnapAssist {
                id: picker
                x: 30; y: 124; width: 680; height: 466
                foreground: fixture.ink; background: fixture.paper; accent: fixture.accent
                windows: ["Documents", "Calendar", "Notes", "Terminal", "Photo Library", "Offline Handbook"].map(title => ({title: title}))
                onPicked: item => fixture.chosen = item.title
                onDismissed: fixture.cancelled = true
            }
        }
    }
    TestCase {
        name: "Snap"
        when: window.visible
        function test_picker() {
            wait(350);
            picker.forceActiveFocus();
            keyClick(Qt.Key_Right);
            keyClick(Qt.Key_Down);
            keyClick(Qt.Key_Return);
            compare(fixture.chosen, "Photo Library");
            keyClick(Qt.Key_Up);
            keyClick(Qt.Key_Left);
            keyClick(Qt.Key_Enter);
            compare(fixture.chosen, "Documents");
            keyClick(Qt.Key_Escape);
            verify(fixture.cancelled);
            mouseClick(picker, 305, 110);
            compare(fixture.chosen, "Calendar");
            scene.grabToImage(result => result.saveToFile("DARK"));
            wait(250);
            fixture.light = true;
            wait(100);
            scene.grabToImage(result => result.saveToFile("LIGHT"));
            wait(250);
            console.log("SNAP_OK");
            Qt.quit();
        }
    }
}
'''


class SnapRenderTests(unittest.TestCase):
    def test_overlay_receives_drag_and_chunked_assist(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            copy_runtime(folder)
            # Qt offscreen has no layer-shell backend. Keep the real message
            # handling, animation and children in an ordinary test window.
            overlay = folder / 'snap/SnapOverlay.qml'
            source = overlay.read_text().replace('PanelWindow {', 'FloatingWindow {')
            source = source[:source.index('    screen: output')] + """
    visible: true
    implicitWidth: 800; implicitHeight: 600
""" + source[source.index('    Rectangle {'):]
            overlay.write_text(source)
            fixture = folder / 'fixture.qml'
            fixture.write_text('''import QtQuick
import QtTest
import Quickshell
import "." as Bar
ShellRoot {
    Bar.SnapOverlay { id: host; foreground: "white"; background: "black"; accent: "blue" }
    TestCase {
        name: "SnapOverlay"
        when: host.visible
        function test_events() {
            host.receive("[0,[20,10,300,500],0,[150,10,492,76],[[12,12,40,52,1,1]],1,1]");
            compare(host.bar.length, 4);
            compare(host.zone[0], 20);
            host.receive("+[0,[400,10,300,500],25,");
            host.receive('["0xab"]]');
            compare(host.token, 25);
            compare(host.bar.length, 0);
            host.receive("[]");
            verify(!host.assisting && !host.message.length);
            console.log("OVERLAY_OK");
            Qt.quit();
        }
    }
}
''')
            code, output = render(fixture, render_environment(folder), 10)
            self.assertEqual(code, 0, output)
            self.assertIn('OVERLAY_OK', output)
            self.assertNotIn('FAIL!', output)
            self.assertNotIn('Error:', output)

    def test_picker_and_layouts(self):
        script = """
        local geometry = dofile("hypr/snap-geometry.lua")
        local plan = geometry.build({width=1440,height=900,scale=1,transform=0,x=0,y=0,reserved={}},12,6,30)
        for _, icon in ipairs(plan.icons) do print(table.concat(icon, ",")) end
        """
        result = subprocess.run(['lua', '-'], input=script, cwd=BAR.parents[1], text=True, capture_output=True, check=True)
        icons = [list(map(int, row.split(','))) for row in result.stdout.splitlines()]
        self.assertEqual(len(icons), 14)
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            copy_runtime(folder)
            dark, light = [capture_path('SNAP', directory, f'snap-{theme}.png') for theme in ('dark', 'light')]
            fixture = folder / 'fixture.qml'
            fixture.write_text(FIXTURE.replace('ICONS', json.dumps(icons)).replace('DARK', str(dark)).replace('LIGHT', str(light)))
            code, output = render(fixture, render_environment(folder), 10)
            self.assertEqual(code, 0, output)
            self.assertIn('SNAP_OK', output)
            for failure in ('FAIL!', 'Error:', 'Unable to assign', 'Binding loop'):
                self.assertNotIn(failure, output)
            self.assertTrue(dark.exists() and light.exists(), output)
            self.assertNotEqual(dark.read_bytes(), light.read_bytes())
