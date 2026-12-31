"""Exercise the real popup and indicator with inert levels and no desktop session."""
from pathlib import Path
import tempfile
import unittest

from layout_render import capture_path, copy_runtime, render, render_environment


class MediaOptionsRenderTests(unittest.TestCase):
    def test_options_and_all_indicator_sizes(self):
        for theme, ink, surface, accent in (("dark", "#e4e5ef", "#191b25", "#eac788"),
                                             ("light", "#202431", "#f5f3ee", "#795729")):
            with self.subTest(theme=theme), tempfile.TemporaryDirectory() as directory:
                folder = Path(directory)
                copy_runtime(folder)
                output = capture_path("MEDIA_MENU", directory, theme)
                fixture = folder / "fixture.qml"
                fixture.write_text(QML.replace("OUTPUT", str(output)).replace("INK", ink)
                                   .replace("SURFACE", surface).replace("ACCENT", accent))
                script = folder / "walker/scripts/actions/tools/music-visualizer.sh"
                script.parent.mkdir(parents=True)
                script.write_text('touch "$HOME/visualizer-requested"')
                environment = render_environment(folder, (800, 640))
                environment["EITR_CODE_ROOT"] = str(folder)
                code, log = render(fixture, environment, 12)
                self.assertEqual(code, 0, log)
                self.assertIn("MEDIA_OPTIONS_OK", log)
                self.assertTrue((folder / "visualizer-requested").exists(), log)
                for diagnostic in ("Error:", "Unable to assign", "Binding loop", "is not a function"):
                    self.assertNotIn(diagnostic, log)
                names = [f"{style}-{size}" for style in ("bars", "line", "mirror", "dots")
                         for size in ("small", "medium", "large")]
                for name in ["panel", "styles", *names]:
                    self.assertGreater(Path(f"{output}-{name}.png").stat().st_size, 100)


QML = '''import QtQuick
import QtTest
import Quickshell
import "." as Bar
import "ChoiceLists.js" as Choices

ShellRoot {
    FloatingWindow {
        id: window
        visible: true
        implicitWidth: 640; implicitHeight: 560
        property Item stripItem: strip
        property var panelFocusWindows: []
        property var outerGaps: [12, 12, 12, 12]
        property string barMediaStyle: "bars"
        property string barMediaSize: "medium"
        property int details: 0
        property int drags: 0
        function updateBarSetting(key, value) {
            if (key === "mediaStyle") barMediaStyle = value;
            if (key === "mediaSize") barMediaSize = value;
        }
        TestEvent { id: pointer }
        TestCase { id: keyboard; when: false; function test_pending() {} }
        Rectangle {
            id: strip
            width: parent.width; height: 30; color: "SURFACE"
            Bar.MediaIndicator {
                id: trigger
                anchors.centerIn: parent
                foreground: "INK"; background: "SURFACE"
                active: false
                onDetailsRequested: window.details++
                onDraggedLeft: window.drags++
                onOptionsRequested: panel.opened = true
            }
        }
        Bar.MediaOptions {
            id: panel
            host: window; target: trigger
            foreground: "INK"; background: "SURFACE"; accent: "ACCENT"
        }
        Grid {
            id: grid
            anchors.bottom: parent.bottom
            columns: 3
            Repeater {
                id: samples
                model: 12
                Rectangle {
                    id: tile
                    required property int index
                    property string style: Choices.mediaStyles[Math.floor(index / 3)].id
                    property string sizeName: Choices.mediaSizes[index % 3].id
                    property alias indicator: sample
                    width: 80; height: 36; color: "SURFACE"
                    Bar.MediaIndicator {
                        id: sample
                        anchors.centerIn: parent
                        style: tile.style; mediaSize: tile.sizeName
                        foreground: "INK"; background: "SURFACE"
                        playing: true
                        sampleLevels: [0.2, 0.66, 1, 0.6, 0.15, 0.43, 0.83, 0.64, 0.38, 0.1, 0.4, 0.7, 1, 0.5, 0.3, 0.1]
                    }
                }
            }
        }
        Timer {
            interval: 150; running: true
            onTriggered: {
                pointer.mouseClick(trigger, 12, 12, Qt.LeftButton, Qt.NoModifier, 1);
                pointer.mousePress(trigger, 26, 12, Qt.LeftButton, Qt.NoModifier, 1);
                pointer.mouseMove(trigger, 4, 12, 1, Qt.LeftButton, Qt.NoModifier);
                pointer.mouseRelease(trigger, 4, 12, Qt.LeftButton, Qt.NoModifier, 1);
                pointer.mouseClick(trigger, 12, 12, Qt.RightButton, Qt.NoModifier, 1);
                if (!panel.opened || window.details !== 1 || window.drags !== 1) throw new Error("Gesture routing");
                capture.start();
            }
        }
        Timer {
            id: launch
            interval: 500
            onTriggered: {
                const button = panel.keyTarget.children[0].children[4];
                pointer.mouseClick(button, button.width / 2, button.height / 2, Qt.LeftButton, Qt.NoModifier, 1);
                if (panel.opened) throw new Error("Visualizer did not dismiss");
                finish.start();
            }
        }
        Timer {
            id: finish
            interval: 150
            onTriggered: { console.log("MEDIA_OPTIONS_OK"); Qt.quit(); }
        }
        Timer {
            id: capture
            interval: 600
            property int pending: 14
            function save(item, name) {
                item.grabToImage(result => {
                    if (!result.saveToFile("OUTPUT-" + name + ".png")) throw new Error("Capture failed");
                    if (--pending === 0) verify();
                });
            }
            function verify() {
                const controls = panel.keyTarget.children[0];
                const styles = controls.children[1], sizes = controls.children[3];
                pointer.mouseClick(styles, 22, styles.height - 20, Qt.LeftButton, Qt.NoModifier, 1);
                pointer.mouseClick(sizes, sizes.width - 24, 16, Qt.LeftButton, Qt.NoModifier, 1);
                if (!panel.opened || window.barMediaStyle !== "mirror" || window.barMediaSize !== "large")
                    throw new Error("Choice dispatch");
                keyboard.keyClick(Qt.Key_Escape);
                if (panel.opened) throw new Error("Escape did not dismiss");
                panel.opened = true;
                launch.start();
            }
            onTriggered: {
                if (panel.revealProgress !== 1 || Bar.SpectrumProvider.consumers.length)
                    throw new Error("Unfinished panel or preview subscription");
                save(panel, "panel");
                save(grid, "styles");
                for (let index = 0; index < samples.count; index++) {
                    const tile = samples.itemAt(index);
                    const sample = tile.indicator;
                    if (sample.width !== [22, 30, 44][index % 3] || sample.height !== 24 || sample.level(2) !== 1)
                        throw new Error("Wrong geometry or spectrum");
                    save(tile, tile.style + "-" + tile.sizeName);
                }
            }
        }
    }
}
'''
