"""Offscreen ratings controls and screenshots using synthetic Store data."""
import os
from pathlib import Path
import tempfile
import unittest

from layout_render import BAR, copy_runtime, render, render_environment

ROOT = BAR.parents[1]


class StoreRatingsRenderTests(unittest.TestCase):
    def test_rating_states_in_both_palettes(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            copy_runtime(folder)
            (folder / 'services/DesktopData.qml').write_text('''pragma Singleton
import QtQuick
QtObject {
    function releaseOwner(owner) {}
    function queryCatalog(name, args, owner, callback) { callback("", {}); }
}
''')
            capture = Path(os.environ.get('EITR_STORE_RATINGS_RENDERS', directory))
            fixture = '''
import QtQuick
import Quickshell
import "." as Bar

FloatingWindow {
    id: window
    visible: true
    implicitWidth: 1000
    implicitHeight: 820
    property int phase: 0
    readonly property bool light: phase >= 3
    readonly property var sample: [
        {id: "eitr", name: "Eitr", description: "Dark desktop theme", kind: "builtin", current: true, previewUrl: "PREVIEW"},
        {id: "eitr-light", name: "Eitr Light", description: "Light desktop theme", kind: "builtin", previewUrl: "PREVIEW"},
        {id: "northern-skies", name: "Northern Skies", description: "Desktop theme", kind: "official", previewUrl: "PREVIEW"}
    ]
    function find(item, name) {
        if (item.objectName === name) return item;
        for (const child of item.children || []) {
            const found = find(child, name);
            if (found) return found;
        }
        return null;
    }
    Bar.StoreContent {
        anchors.fill: parent
        id: panel
        live: false
        opened: true
        property var reply
        transport: function(name, args, callback) {
            if (name !== "vote") { callback("", {}); return; }
            if (args.item !== "themes/official/eitr" || args.kind !== "themes") throw new Error("Unexpected vote target");
            reply = callback;
        }
    }
    Binding { target: Bar.SettingsPalette; property: "themeBackground"; value: window.light ? "#f4f2e8" : "#181824" }
    Binding { target: Bar.SettingsPalette; property: "themeForeground"; value: window.light ? "#202824" : "#cdd6f4" }
    Binding { target: Bar.SettingsPalette; property: "themeAccent"; value: window.light ? "#6f5a2c" : "#9a815c" }
    Binding { target: Bar.SiteStyle; property: "light"; value: window.light }

    function show() {
        const state = phase % 3;
        panel.ratings.votes = {"themes/official/eitr": 4};
        panel.ratings.summaries = {"themes/official/eitr": {count: 12, average: 4.3},
                                    "themes/official/eitr-light": {count: 2},
                                    "themes/official/northern-skies": {count: 6, average: 4.5}};
        panel.installed = sample.slice(0, 2);
        panel.openDetail(sample[state]);
        captureTimer.start();
    }

    Timer {
        id: captureTimer
        interval: 350
        onTriggered: {
            const state = window.phase % 3;
            const star = window.find(panel, "store-rating-star-4");
            const remove = window.find(panel, "store-rating-remove");
            const summary = window.find(panel, "store-rating-summary");
            const wanted = ["★ 4.3 (12)", "Not enough ratings", "★ 4.5 (6)"][state];
            if (star.visible !== (state !== 2) || star.selected !== (state === 0) ||
                    remove.visible !== (state === 0) || summary.text !== wanted)
                throw new Error("Unexpected rating state " + state + ": " + summary.text);
            const name = ["rated", "unrated", "not-installed"][state];
            panel.grabToImage(result => {
                const filename = "CAPTURE/" + (window.light ? "light" : "dark") + "-rating-" + name + ".png";
                if (!result.saveToFile(filename)) throw new Error("Capture failed");
                if (window.phase === 0) {
                    star.clicked();
                    if (star.enabled || !panel.ratings.pending) throw new Error("Vote should be busy");
                    panel.reply("Daily voting limit reached.", {});
                    if (!star.enabled || panel.ratings.error !== "Daily voting limit reached.")
                        throw new Error("Vote error missing");
                    remove.clicked();
                    panel.reply("", {});
                    if (remove.visible || star.selected) throw new Error("Removal did not clear local stars");
                }
                window.phase++;
                if (window.phase === 6) { console.log("RATINGS_RENDER_OK"); Qt.quit(); }
                else Qt.callLater(window.show);
            });
        }
    }

    Component.onCompleted: Qt.callLater(show)
}
'''
            path = folder / 'ratings.qml'
            path.write_text(fixture.replace('PREVIEW', (ROOT / 'themes/eitr/preview.png').as_uri())
                            .replace('CAPTURE', str(capture)))
            code, output = render(path, render_environment(folder), 15)
            self.assertEqual(code, 0, output)
            self.assertIn('RATINGS_RENDER_OK', output)
            for error in ('TypeError', 'ReferenceError', 'Unable to assign', 'Error:'):
                self.assertNotIn(error, output)
            for palette in ('dark', 'light'):
                for name in ('rated', 'unrated', 'not-installed'):
                    self.assertTrue((capture / f'{palette}-rating-{name}.png').is_file())
