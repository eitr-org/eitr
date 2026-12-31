"""Drive both brightness controls offscreen with an inert DesktopData and no helper scripts."""
from pathlib import Path
import tempfile
import unittest

from layout_render import copy_runtime, render, render_environment

DATA = '''pragma Singleton
import QtQuick
QtObject {
    property var topics: ({})
    property var powerDomain: ({busy: false})
    property var client: ({detachAction: function(id) {}})
    function observe() { return ""; }
    function releaseOwner(owner) {}
    function refresh(topic) {}
    property var writes: []
    function displayAction(name, args, owner, callback) {
        writes.push({name, args, owner, callback});
    }
}
'''

FIXTURE = '''import QtQuick
import Quickshell
import "." as Bar
ShellRoot {
    FloatingWindow {
        implicitWidth: 440; implicitHeight: 600
        Bar.BarMoment {
            id: moment
            width: 208; height: 30
            host: QtObject { property bool verticalBar: false; property color barFg: "white" }
            payload: ({kind: "brightness", level: 30})
        }
        Bar.BrightnessMenu {
            id: panel
            target: null; foreground: "white"; background: "black"; accent: "gold"
            state: ({available: true, kind: "ddc", maximum: 255, value: 40})
        }
        Timer {
            interval: 100; running: true
            property bool accepting: true
            property int level: -1
            function submit(payload) { level = payload.level; }
            function check(ok, message) { if (!ok) throw new Error(message); }
            function run() {
                const writes = Bar.DesktopData.writes;
                Bar.LevelMoments.register(this);
                panel.applyValue(50);
                panel.applyValue(55);
                panel.applyValue(60);
                check(writes.length === 1 && writes[0].name === "brightness" && writes[0].owner === panel
                    && writes[0].args.value === 50 && writes[0].args.maximum === 255, "panel write");
                check(Bar.DisplayService.brightnessPaused, "read during write");
                writes.shift().callback("", {available: true, kind: "ddc", maximum: 255, value: 49});
                check(level === 49 && panel.state.value === 49 && writes.length === 1
                    && writes[0].args.value === 60 && Bar.DisplayService.brightnessPaused, "pending slider value");
                writes.shift().callback("outcome-unknown", {});
                check(!panel.state.available && !Bar.DisplayService.brightnessPaused && !writes.length, "failed write");
                moment.setLevel(0);
                moment.setLevel(42);
                moment.setLevel(80);
                check(writes.length === 1 && writes[0].name === "brightness-moment"
                    && writes[0].owner === moment && writes[0].args.value === 1, "moment minimum");
                writes.shift().callback("", {});
                check(writes.length === 1 && writes[0].args.value === 80, "pending moment value");
                writes.shift().callback("outcome-unknown", {});
                check(!writes.length, "unexpected replay");
            }
            onTriggered: {
                try { run(); console.log("WRITES_OK"); }
                catch (error) { console.log("WRITES_FAIL " + error.message); }
                Qt.quit();
            }
        }
    }
}
'''


class BrightnessActionRenderTests(unittest.TestCase):
    def test_latest_value_and_slider_feedback(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            copy_runtime(folder)
            (folder / 'services/DesktopData.qml').write_text(DATA)
            fixture = folder / 'fixture.qml'
            fixture.write_text(FIXTURE)
            code, output = render(fixture, render_environment(folder), 15)
            self.assertEqual(code, 0, output)
            self.assertIn('WRITES_OK', output, output)
