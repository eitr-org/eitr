"""The lockscreen cards' preview button asks for a preview without choosing the design."""
import json
from pathlib import Path
import tempfile
import unittest

from layout_render import BAR, capture_path, render, render_environment


class PicturePreviewButtonTests(unittest.TestCase):
    def test_preview_button_requests_a_preview_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            image = capture_path('LOCKSCREEN_PREVIEW', root, 'lockscreen-preview-button.png')
            harness = root / 'preview_button.qml'
            harness.write_text(f'''
import {json.dumps(BAR.as_uri())}
import QtQuick
import QtQuick.Window
import Quickshell

ShellRoot {{
    Window {{
        id: window
        visible: true
        width: 420; height: 180
        color: SettingsPalette.background
        property var chosen: []
        property var previewed: []
        PictureChoices {{
            id: cards
            x: 12; y: 12; width: parent.width - 24
            kind: "lockscreen"; previewable: true
            foreground: SettingsPalette.foreground; background: SettingsPalette.background; accent: SettingsPalette.accent
            choices: [{{id: "eitr", label: "Eitr"}}, {{id: "nothing", label: "Nothing"}}]
            current: "eitr"
            onChosen: value => window.chosen = window.chosen.concat([value])
            onPreviewRequested: value => window.previewed = window.previewed.concat([value])
        }}
        function find(item, name) {{ if (item.objectName === name) return item; for (const child of item.children || []) {{ const found = find(child, name); if (found) return found; }} return null; }}
        Timer {{
            interval: 400; running: true
            onTriggered: {{
                const button = window.find(cards, "preview-nothing");
                if (!button || !button.visible) {{ Qt.exit(1); return; }}
                button.clicked();
                if (JSON.stringify(window.previewed) !== '["nothing"]' || window.chosen.length) {{ Qt.exit(2); return; }}
                window.contentItem.grabToImage(result => Qt.exit(result.saveToFile({json.dumps(str(image))}) ? 0 : 3));
            }}
        }}
    }}
}}
''')
            status, log = render(harness, render_environment(root), timeout=15)
            self.assertEqual(status, 0, log)
            self.assertNotIn('ReferenceError', log)
            self.assertNotIn('TypeError', log)


if __name__ == '__main__':
    unittest.main()
