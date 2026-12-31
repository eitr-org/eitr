"""Timed lyrics keep line heights, follow the current line and seek on click."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

BAR = Path(__file__).resolve().parents[1]
ROOT = BAR.parents[1]

QML = '''import QtQuick
import Quickshell
import "BAR" as Bar
ShellRoot {
    FloatingWindow {
        implicitWidth: 220; implicitHeight: 200; color: "black"
        Bar.MediaLyrics {
            id: lyrics
            anchors.fill: parent
            foreground: "white"; accent: "gold"
            position: 0
            canSeek: true
            property real sought: -1
            onSeekRequested: time => sought = time
            text: "[00:01.00]It's a nightmare\\n[00:02.00]We're living in a nightmare\\n[00:03.00]Everyone's living so scared\\n[00:04.00]They're virtually unaware"
        }
        Timer {
            interval: 300; running: true
            onTriggered: {
                try { check(); } catch (error) { console.log("LYRICS_FAIL " + error.message); Qt.quit(); }
            }
            function check() {
                const view = lyrics.children[0];
                const heights = position => {
                    lyrics.position = position;
                    const result = [];
                    for (let index = 0; index < 4; index++) result.push(view.itemAtIndex(index).height);
                    return JSON.stringify(result);
                };
                const first = heights(1.5);
                for (const position of [2.5, 3.5, 4.5])
                    if (heights(position) !== first) throw new Error("Line heights changed: " + first + " " + heights(position));
                if (JSON.parse(first)[1] <= JSON.parse(first)[0]) throw new Error("Wrapping line did not reserve two rows: " + first);
                const line = view.itemAtIndex(3);
                line.children[2].clicked(null);
                if (lyrics.sought !== 4) throw new Error("Click did not seek: " + lyrics.sought);
                lyrics.position = 4.5;
                follow.start();
            }
        }
        Timer {
            id: follow
            interval: 700
            onTriggered: {
                const view = lyrics.children[0];
                const line = view.itemAtIndex(3);
                const centre = line.mapToItem(lyrics, 0, line.height / 2).y;
                if (Math.abs(centre - lyrics.height / 2) > 2) console.log("LYRICS_FAIL current line not centred: " + centre);
                else console.log("LYRICS_OK");
                Qt.quit();
            }
        }
    }
}'''


class MediaLyricsTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("quickshell"), "Quickshell required")
    def test_current_line_keeps_heights(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / "shell.qml"
            fixture.write_text(QML.replace("BAR", BAR.as_uri()))
            environment = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                               QML_IMPORT_PATH=str(ROOT / "quickshell"), EITR_CODE_ROOT=str(ROOT),
                               XDG_CONFIG_HOME=directory, XDG_STATE_HOME=directory, XDG_DATA_HOME=directory,
                               XDG_CACHE_HOME=directory, XDG_RUNTIME_DIR=directory,
                               DBUS_SESSION_BUS_ADDRESS="unix:path=/nonexistent")
            result = subprocess.run(["quickshell", "-p", str(fixture)], env=environment,
                                    text=True, capture_output=True, timeout=10)
            output = result.stdout + result.stderr
            self.assertIn("LYRICS_OK", output, output)


if __name__ == "__main__":
    unittest.main()
