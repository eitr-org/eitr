"""Render the idle settings card in both theme modes with isolated preferences."""
import json
from pathlib import Path
import tempfile
import unittest

from layout_render import BAR, capture_path, render, render_environment


class IdleSettingsRenderTests(unittest.TestCase):
    def test_idle_card_renders_and_rejects_out_of_order_steps(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dark = capture_path('IDLE', root, 'idle-settings-dark.png')
            light = capture_path('IDLE', root, 'idle-settings-light.png')
            harness = root / 'idle_settings.qml'
            harness.write_text(f'''
import {json.dumps(BAR.as_uri())}
import QtQuick
import QtQuick.Window
import Quickshell

ShellRoot {{
    Window {{
        id: window
        visible: true
        width: 540
        height: 462
        Rectangle {{ anchors.fill: parent; color: SettingsPalette.background }}
        SettingsIdleCard {{
            id: card
            x: 18; y: 18; width: parent.width - 36
            context: ({{active: true, live: true, page: "lockscreen"}})
        }}
        Timer {{
            interval: 350; repeat: true; running: true
            onTriggered: {{
                if (!card.loaded) return;
                stop();
                if (!card.ordered || card.dirty || card.draft.dim.minutes * 60 !== 840
                        || card.y + card.height > window.height) Qt.exit(1);
                else window.contentItem.grabToImage(function(darkImage) {{
                    if (!darkImage.saveToFile({json.dumps(str(dark))})) {{ Qt.exit(2); return; }}
                    SettingsPalette.themeBackground = "#f4f2ed";
                    SettingsPalette.themeForeground = "#242422";
                    SettingsPalette.themeAccent = "#775122";
                    card.edit("lock", {{minutes: 10}});
                    if (card.ordered || !card.dirty) {{ Qt.exit(3); return; }}
                    card.edit("dim", {{enabled: false}});
                    if (!card.ordered) {{ Qt.exit(4); return; }}
                    card.edit("lock", {{minutes: 15}});
                    lightCapture.start();
                }});
            }}
        }}
        Timer {{
            id: lightCapture
            interval: 300
            onTriggered: window.contentItem.grabToImage(function(lightImage) {{
                Qt.exit(lightImage.saveToFile({json.dumps(str(light))}) ? 0 : 5);
            }})
        }}
    }}
}}
''')
            status, log = render(harness, render_environment(root), timeout=15)
            self.assertEqual(status, 0, log)
            self.assertNotIn('ReferenceError', log)
            self.assertNotIn('TypeError', log)
            for image in (dark, light):
                self.assertGreater(image.stat().st_size, 1000)


if __name__ == '__main__':
    unittest.main()
