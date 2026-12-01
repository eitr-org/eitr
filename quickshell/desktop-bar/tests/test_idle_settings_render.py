"""Render the idle settings card in both theme modes with isolated preferences."""
import json
from pathlib import Path
import tempfile
import unittest

from layout_render import BAR, capture_path, render, render_environment


class IdleSettingsRenderTests(unittest.TestCase):
    def test_idle_sheet_opens_from_the_row_and_rejects_out_of_order_steps(self):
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
        width: 560
        height: 520
        Rectangle {{ anchors.fill: parent; color: SettingsPalette.background }}
        ToggleRow {{
            id: idleRow
            x: 18; y: 12; width: parent.width - 36
            text: "Idle Lock"; description: "Run the enabled idle steps automatically."
            foreground: SettingsPalette.foreground; accent: SettingsPalette.accent
            checked: true; editable: true
            onEditRequested: sheet.open()
        }}
        SettingsIdleSheet {{
            id: sheet
            // Not live: the test must never save or restart the real hypridle.
            context: ({{active: true, live: false, page: "lockscreen"}})
        }}
        Timer {{
            interval: 350; running: true
            onTriggered: {{
                sheet.draft = {{dim: {{enabled: true, minutes: 14}}, lock: {{enabled: true, minutes: 15}}, screenOff: {{enabled: true, minutes: 30}}, suspend: {{enabled: true, minutes: 60}}}};
                idleRow.editRequested();
                darkCapture.start();
            }}
        }}
        Timer {{
            id: darkCapture
            interval: 400
            onTriggered: {{
                if (!sheet.opened || !sheet.loaded || !sheet.ordered) {{ Qt.exit(1); return; }}
                window.contentItem.grabToImage(function(darkImage) {{
                    if (!darkImage.saveToFile({json.dumps(str(dark))})) {{ Qt.exit(2); return; }}
                    SettingsPalette.themeBackground = "#f4f2ed";
                    SettingsPalette.themeForeground = "#242422";
                    SettingsPalette.themeAccent = "#775122";
                    sheet.edit("lock", {{minutes: 10}});
                    if (sheet.ordered) {{ Qt.exit(3); return; }}
                    sheet.edit("dim", {{enabled: false}});
                    if (!sheet.ordered) {{ Qt.exit(4); return; }}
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
