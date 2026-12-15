"""Render bundled cards and send real wheel events to the two Store detail views."""
import json
from pathlib import Path
import tempfile
import unittest

from eitr_plugin_bundled import BundledPlugins
from layout_render import BAR, capture_path, copy_runtime, render, render_environment


class StoreInteractionTests(unittest.TestCase):
    def test_cards_and_detail_wheels(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            copy_runtime(folder)
            (folder / 'plugins/PluginRegistry.qml').write_text('''pragma Singleton
import QtQuick
QtObject {
    property var installed: []
    property var entries: []
    function pluginErrors(plugin) { return []; }
    function errorDetails(plugin) { return ""; }
}
''')
            fixture = folder / 'fixture.qml'
            fixture.write_text(FIXTURE.replace('BUNDLED', json.dumps(BundledPlugins().bundled_catalog()))
                               .replace('PREVIEW', (BAR.parents[1] / 'themes/eitr/preview.png').as_uri())
                               .replace('OUTPUT', str(capture_path('STORE', folder, ''))))
            code, output = render(fixture, render_environment(folder, (1100, 760)), 25)
            self.assertEqual(code, 0, output)
            self.assertIn('CARDS_OK', output)
            self.assertIn('WHEELS_OK', output)
            for error in ('FAIL!', 'TypeError', 'ReferenceError', 'Unable to assign', 'Error:'):
                self.assertNotIn(error, output)


FIXTURE = '''import QtQuick
import Quickshell
import QtTest
import "." as Bar

ShellRoot {
    FloatingWindow {
        id: window
        visible: true; implicitWidth: 1100; implicitHeight: 760
        Bar.StoreContent { id: panel; anchors.fill: parent; live: false; opened: true }
    }
    TestCase {
        id: checks
        name: "StoreInteraction"
        when: window.visible
        readonly property var bundled: BUNDLED
        readonly property var weather: bundled.find(entry => entry.id === "weather")
        readonly property var local: Object.assign({}, weather, {icon: weather.previewUrl, enabled: true})
        property bool saved: false
        function capture(name) {
            saved = false;
            panel.grabToImage(result => { checks.saved = result.saveToFile("OUTPUT/" + name + ".png"); });
            tryCompare(checks, "saved", true);
        }
        function wheel(view, delta) {
            mouseWheel(view, view.width / 2, view.height / 2, 0, delta, Qt.NoButton);
            wait(250);
        }
        function test_cards() {
            panel.kind = "plugins";
            panel.updateCheck = {pending: 0, date: new Date(2026, 10, 23, 10, 30), error: ""};
            panel.installed = [local];
            panel.availableItems = bundled.concat([{id: "art", name: "Gallery", kind: "official",
                description: "Full preview", previewUrl: "PREVIEW"}]);
            wait(300);
            capture("store-cards");
            for (const entry of panel.availableItems) {
                const card = findChild(panel, "card-" + entry.id);
                verify(!!card);
                const art = card.children.find(child => child.iconOnly !== undefined);
                const image = art.children.find(child => child.fillMode !== undefined);
                tryCompare(image, "status", Image.Ready);
                compare(image.width, entry.builtin ? 64 : art.width);
                compare(image.height, entry.builtin ? 64 : art.height);
                compare(findChild(card, "install-" + entry.id).visible, entry.id !== weather.id);
            }
            console.log("CARDS_OK");
        }
        function checkOverflow(detail) {
            const grid = panel.scroll;
            verify(grid.contentHeight > grid.height && detail.contentHeight > detail.height);
            wheel(detail, -120);
            verify(detail.contentY > 0);
            compare(grid.contentY, 0);
            detail.contentY = detail.contentHeight - detail.height;
            wheel(detail, -120);
            compare(grid.contentY, 0);
        }
        function test_wheel() {
            const rows = Array.from({length: 16}, (_, index) =>
                Object.assign({}, local, {id: "sample-" + index, name: "Widget " + (index + 1)}));
            panel.kind = "plugins";
            panel.tab = "installed";
            panel.installed = [local].concat(rows);
            Bar.PluginRegistry.installed = [local];
            wait(200);
            const grid = panel.scroll;
            verify(grid.contentHeight > grid.height);
            panel.activate(local, true);
            wait(150);
            const sheet = findChild(panel, "installed-plugin-scroll");
            verify(sheet.visible && sheet.contentHeight <= sheet.height);
            wheel(sheet, -120);
            capture("store-sheet");
            panel.managing = null;
            capture("store-grid-after-wheel");
            compare(grid.contentY, 0);
            const longText = "Line of content\\n".repeat(80);
            Bar.PluginRegistry.installed = [Object.assign({}, local, {description: longText})];
            panel.activate(local, true);
            wait(150);
            checkOverflow(sheet);
            panel.managing = null;
            wheel(grid, -120);
            verify(grid.contentY > 0);
            grid.cancelFlick();
            panel.tab = "discover";
            for (const kind of ["plugins", "themes", "lockscreens", "wallpapers"]) {
                panel.kind = kind;
                panel.availableItems = rows;
                panel.installed = [];
                panel.openDetail({id: "long", name: "Long", description: longText});
                wait(150);
                checkOverflow(panel.detailScroll);
                panel.closeDetail();
                if (kind !== "plugins") {
                    panel.openDetail({id: "short", name: "Short"});
                    wait(100);
                    verify(panel.detailScroll.contentHeight <= panel.detailScroll.height);
                    wheel(panel.detailScroll, -120);
                    compare(grid.contentY, 0);
                    panel.closeDetail();
                }
            }
            console.log("WHEELS_OK");
        }
        function cleanupTestCase() { Qt.quit(); }
    }
}
'''
