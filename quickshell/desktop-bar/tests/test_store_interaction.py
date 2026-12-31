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

    def test_review_owner_isolated_on_cancel_and_released_on_close(self):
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
            (folder / 'services/DesktopData.qml').write_text('''pragma Singleton
import QtQuick
QtObject {
    property var queries: []
    property var released: []
    function queryCatalog(name, args, owner, callback) {
        queries.push({name: name, args: args, owner: owner, callback: callback});
        return queries.length;
    }
    function releaseOwner(owner) {
        released.push(owner);
        queries = queries.filter(entry => entry.owner !== owner);
    }
}
''')
            fixture = folder / 'review_owner.qml'
            fixture.write_text('''import QtQuick
import Quickshell
import QtTest
import "." as Bar

ShellRoot {
    FloatingWindow {
        id: window
        visible: true; implicitWidth: 1100; implicitHeight: 760
        Bar.StoreContent { id: panel; anchors.fill: parent; live: true; opened: false }
    }
    TestCase {
        name: "StoreReviewOwner"
        when: window.visible
        function findButton(item, label) {
            if (!item) return null;
            if (item.text === label && typeof item.clicked === "function") return item;
            if (item.contentItem) {
                const inside = findButton(item.contentItem, label);
                if (inside) return inside;
            }
            for (const child of item.children || []) {
                const found = findButton(child, label);
                if (found) return found;
            }
            return null;
        }
        function check(condition, message) {
            if (!condition) { console.error("ASSERT_FAIL: " + message); verify(condition, message); }
        }
        function test_review_cancel_and_close() {
            panel.opened = true;
            wait(150);
            const initialCatalogQueries = Bar.DesktopData.queries.filter(entry => entry.owner === panel).length;
            check(initialCatalogQueries > 0, "initial catalog queries: " + initialCatalogQueries);
            panel.kind = "plugins";
            panel.prepareReview({id: "weather"});
            const prepareEntry = Bar.DesktopData.queries.find(entry => entry.name === "prepare");
            check(!!prepareEntry, "prepare query");
            const reviewOwner = prepareEntry.owner;
            check(reviewOwner !== panel, "review owner distinct from panel");
            const beforeEscapeCatalog = Bar.DesktopData.queries.filter(entry => entry.owner === panel).length;
            check(beforeEscapeCatalog > 0, "catalog queries before escape");
            keyClick(Qt.Key_Escape);
            check(!panel.nativeReviewing, "escape closed review");
            check(Bar.DesktopData.released.includes(reviewOwner), "escape released reviewOwner");
            check(!Bar.DesktopData.released.includes(panel), "escape must not release panel");
            check(Bar.DesktopData.queries.filter(entry => entry.owner === panel).length === beforeEscapeCatalog, "catalog queries survive escape");

            // Second review: source & advice use reviewOwner, Cancel button releases only reviewOwner.
            Bar.DesktopData.released = [];
            panel.prepareReview({id: "weather"});
            const secondPrepare = Bar.DesktopData.queries.find(entry => entry.name === "prepare");
            check(!!secondPrepare && secondPrepare.owner === reviewOwner, "second prepare uses reviewOwner");
            secondPrepare.callback("", {review: {token: "tok", url: "https://example.invalid/p", qml: [{path: "Main.qml"}], assistant: true}});
            panel.loadReviewSource("Main.qml", 0);
            const sourceEntry = Bar.DesktopData.queries.find(entry => entry.name === "source");
            check(!!sourceEntry && sourceEntry.owner === reviewOwner, "source uses reviewOwner");
            const adviceBtn = findButton(panel, "Ask the AI to check");
            check(!!adviceBtn, "advice button found");
            adviceBtn.clicked();
            const adviceEntry = Bar.DesktopData.queries.find(entry => entry.name === "advice");
            check(!!adviceEntry && adviceEntry.owner === reviewOwner, "advice uses reviewOwner");
            const reviewSheet = findChild(panel, "native-review");
            const cancelBtn = findButton(reviewSheet, "Cancel");
            check(!!cancelBtn, "cancel button found");
            cancelBtn.clicked();
            check(!panel.nativeReviewing, "cancel closed review");
            check(Bar.DesktopData.released.includes(reviewOwner), "cancel released reviewOwner");
            check(!Bar.DesktopData.released.includes(panel), "cancel must not release panel");
            check(Bar.DesktopData.queries.filter(entry => entry.owner === panel).length === beforeEscapeCatalog, "catalog queries survive cancel");

            // Closing the Store releases both panel and reviewOwner.
            Bar.DesktopData.released = [];
            panel.opened = false;
            check(Bar.DesktopData.released.includes(panel), "close released panel");
            check(Bar.DesktopData.released.includes(reviewOwner), "close released reviewOwner");
            console.log("REVIEW_OWNER_OK");
        }
        function cleanupTestCase() { Qt.quit(); }
    }
}
''')
            code, output = render(fixture, render_environment(folder, (1100, 760)), 20)
            self.assertEqual(code, 0, output)
            self.assertIn('REVIEW_OWNER_OK', output)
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
