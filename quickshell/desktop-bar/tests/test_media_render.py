"""Exercise the actual Media page, its controls and the compact card without MPRIS or LRCLIB."""
from pathlib import Path
import tempfile
import unittest

from layout_render import copy_runtime, render, render_environment

DATA = '''pragma Singleton
import QtQuick
QtObject {
    property var requests: []
    function queryLyrics(args, owner, callback) {
        requests = requests.concat([args]);
        return "fixture";
    }
    function cancelQuery(id) {}
}
'''

FIXTURE = '''import QtQuick
import QtTest
import Quickshell
import Quickshell.Services.Mpris
import "." as Bar
ShellRoot {
    QtObject {
        id: preferences
        property bool barLyrics: false
        property var changes: []
        function updateBarSetting(key, value) {
            changes = changes.concat([key + "=" + value]);
            if (key === "lyrics") barLyrics = value === "yes";
        }
    }
    QtObject {
        id: mock
        property string identity: "Player"
        property string trackTitle: "Song"
        property string trackArtist: "Artist"
        property string trackAlbum: "Album"
        property string trackArtUrl: ""
        property var metadata: ({})
        property bool canControl: true
        property bool canSeek: true
        property bool canPause: true
        property bool canTogglePlaying: true
        property bool canGoPrevious: false
        property bool canGoNext: false
        property bool isPlaying: false
        property bool lengthSupported: true
        property bool positionSupported: true
        property real length: 3600
        property real position: 61
        property bool loopSupported: true
        property int loopState: MprisLoopState.None
        property bool shuffleSupported: true
        property bool shuffle: false
        property int toggles: 0
        property int stops: 0
        function stop() { stops++; }
        function togglePlaying() { toggles++; }
    }
    FloatingWindow {
        implicitWidth: 612; implicitHeight: 500
        Bar.MediaPage {
            id: page
            width: parent.width; height: 340
            host: preferences; player: mock; active: true
            foreground: "white"; accent: "gold"; background: "black"
        }
        Bar.MediaCard {
            id: card
            y: 350; width: 416; compact: true
            player: mock; active: true; foreground: "white"; accent: "gold"
        }
        TestEvent { id: pointer }
        TestCase { when: false; function test_pending() {} }
        Timer {
            interval: 250; running: true
            function check(condition, message) { if (!condition) throw new Error(message); }
            function find(item, matches) {
                if (matches(item)) return item;
                for (const child of item.children) {
                    const found = find(child, matches);
                    if (found) return found;
                }
                return null;
            }
            function button(root, name) {
                return find(root, item => item.modelData && item.modelData.action === name);
            }
            function label(root, text) {
                return find(root, item => item.visible && item.text === text);
            }
            function click(item) {
                check(item && item.visible, "missing button");
                pointer.mouseClick(item, item.width / 2, item.height / 2, Qt.LeftButton, Qt.NoModifier, 1);
            }
            function run() {
                const progress = find(page, item => item.sustaining !== undefined);
                TEST_BODY
            }
            onTriggered: {
                try { run(); console.log("MEDIA_OK"); }
                catch (error) { console.log("MEDIA_FAIL " + error.message + " " + error.stack); }
                Qt.quit();
            }
        }
    }
}
'''


class MediaRenderTests(unittest.TestCase):
    def exercise(self, body):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            copy_runtime(folder)
            (folder / 'services/DesktopData.qml').write_text(DATA)
            fixture = folder / 'fixture.qml'
            fixture.write_text(FIXTURE.replace('TEST_BODY', body))
            code, output = render(fixture, render_environment(folder), 15)
            self.assertEqual(code, 0, output)
            self.assertIn('MEDIA_OK', output, output)

    def test_hour_and_seeking_in_progress_and_compact_card(self):
        self.exercise('''
            for (const surface of [progress, card]) {
                check(label(surface, "1:00:00"), "missing hour duration on " + surface);
                check(label(surface, "01:01"), "missing polled time on " + surface);
                const track = find(surface, item => item.fraction !== undefined);
                const start = track.width / 4;
                pointer.mouseClick(track, start, 6, Qt.LeftButton, Qt.NoModifier, 1);
                check(mock.position === 900, "click did not seek");
                pointer.mousePress(track, start, 6, Qt.LeftButton, Qt.NoModifier, 1);
                pointer.mouseMove(track, 3 * start, 6, 1, Qt.LeftButton, Qt.NoModifier);
                check(mock.position === 900 && label(surface, "45:00"), "drag preview");
                pointer.mouseRelease(track, 3 * start, 6, Qt.LeftButton, Qt.NoModifier, 1);
                check(mock.position === 2700, "release did not commit");
                mock.positionSupported = false;
                pointer.mouseClick(track, start, 6, Qt.LeftButton, Qt.NoModifier, 1);
                check(mock.position === 2700, "unsupported seek");
                mock.positionSupported = true;
            }
        ''')

    def test_controls_cycle_loop_and_live_stream_stops_on_both_surfaces(self):
        self.exercise('''
            for (const state of [MprisLoopState.Playlist, MprisLoopState.Track, MprisLoopState.None]) {
                click(button(page, "loop"));
                check(mock.loopState === state, "wrong loop state " + mock.loopState);
            }
            mock.canPause = false;
            mock.canSeek = false;
            mock.canTogglePlaying = false;
            pointer.mouseClick(progress, 100, 6, Qt.LeftButton, Qt.NoModifier, 1);
            check(mock.position === 61, "sought in a stream");
            for (const surface of [page, card]) click(button(surface, "togglePlaying"));
            check(mock.stops === 2 && mock.toggles === 0, "expected two stops, got " + mock.stops);
            for (const surface of [progress, card]) {
                check(label(surface, "● Live"), "no Live label on " + surface);
                check(!find(surface, item => item.visible && typeof item.text === "string"
                    && item.text.includes(":")), "visible stream duration");
            }
        ''')

    def test_online_lyrics_require_consent_and_follow_preferences(self):
        self.exercise('''
            const lyrics = button(page, "lyrics");
            click(lyrics);
            check(page.asking && !preferences.barLyrics, "lyrics skipped consent");
            click(label(page, "Not now"));
            mock.trackTitle = "Next song";
            click(lyrics);
            check(!preferences.changes.length && !Bar.DesktopData.requests.length, "early lookup or write");
            click(label(page, "Turn on"));
            check(!page.asking && preferences.changes.join() === "lyrics=yes", "missing opt-in");
            const requests = Bar.DesktopData.requests;
            check(requests.length === 1 && requests[0].title === "Next song"
                && requests[0].duration === 3600, "wrong consented lookup");
            click(lyrics);
            mock.trackTitle = "Offline";
            check(preferences.changes.join() === "lyrics=yes,lyrics=no" && !preferences.barLyrics
                && Bar.DesktopData.requests.length === 1, "lookup after opt-out");
        ''')
