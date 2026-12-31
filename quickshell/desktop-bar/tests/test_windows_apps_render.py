"""Offscreen QML render tests for Settings > Windows VM and its Apps section."""
import os
from pathlib import Path
import shutil
import tempfile
import unittest

from layout_render import BAR, capture_path, copy_runtime, render, render_environment


class WindowsAppsRenderTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("quickshell"), "Quickshell required")
    def test_windows_vm_settings_states_render_cleanly_offscreen(self):
        for theme, foreground, background in (("dark", "#e4e5ef", "#191b25"), ("light", "#202431", "#f5f3ee")):
            with self.subTest(theme=theme), tempfile.TemporaryDirectory(prefix="windows-apps-") as directory:
                folder = Path(directory)
                copy_runtime(folder)
                output_dir = capture_path("WINDOWS_APPS", directory, "placeholder").parent
                fixture = '''import QtQuick
import Quickshell
import Eitr as Eitr
import "." as Bar

ShellRoot {
    id: root
    QtObject {
        id: host
        property color foreground: "FOREGROUND"
        property color background: "BACKGROUND"
        property color accent: "#9a815c"
        property bool live: false
        property bool windowsBusy: false
        property bool windowsRefreshing: false
        property string windowsError: ""
        property var windowsSummary: ({state: "not_installed", installed: false, detail: "", remoteapp_enabled: false, remoteapp_pending: false, apps: []})
        property var actions: []
        function refreshWindowsSummary() { actions = actions.concat(["refresh"]); }
        function runWindowsDesktop() { actions = actions.concat(["desktop"]); }
        function runWindowsAction(args, isRefresh) { actions = actions.concat([args.join(" ")]); }
    }
    Binding { target: Bar.SettingsInk; property: "background"; value: host.background }
    FloatingWindow {
        id: window
        visible: true
        implicitWidth: 760
        implicitHeight: 620
        color: host.background
        Rectangle {
            id: surface
            anchors.fill: parent
            color: host.background
            Bar.SettingsWindowsVmPage {
                id: page
                anchors.left: parent.left
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.margins: 24
                context: host
            }
        }
    }
    Timer {
        interval: 220
        running: true
        repeat: true
        property int phase: 0
        readonly property var states: [
            {
                name: "running-apps",
                summary: {
                    state: "running", installed: true, edition: "11", ram_gb: 6, cores: 4, disk_gb: 64,
                    shared_dir: "/home/explorer/Windows", remoteapp_enabled: true, remoteapp_pending: false,
                    apps: [
                        {id: "excel", name: "Microsoft Excel", exe: "C:\\\\Office\\\\EXCEL.EXE", description: "Spreadsheet", icon: "", enabled: true},
                        {id: "word", name: "Microsoft Word", exe: "C:\\\\Office\\\\WINWORD.EXE", description: "Word processor", icon: "", enabled: true},
                        {id: "notepad", name: "Notepad", exe: "C:\\\\Windows\\\\System32\\\\notepad.exe", description: "Text editor", icon: "", enabled: false}
                    ]
                }
            },
            {
                name: "remoteapp-disabled",
                summary: {
                    state: "running", installed: true, edition: "11", ram_gb: 6, cores: 4, disk_gb: 64,
                    shared_dir: "/home/explorer/Windows", remoteapp_enabled: false, remoteapp_pending: false,
                    apps: []
                }
            },
            {
                name: "stopped",
                summary: {
                    state: "stopped", installed: true, edition: "11", ram_gb: 6, cores: 4, disk_gb: 64,
                    shared_dir: "/home/explorer/Windows", remoteapp_enabled: true, remoteapp_pending: false,
                    apps: [
                        {id: "notepad", name: "Notepad", exe: "C:\\\\Windows\\\\System32\\\\notepad.exe", description: "Text editor", icon: "", enabled: true}
                    ]
                }
            },
            {
                name: "installing",
                summary: {
                    state: "installing", installed: true, edition: "11", ram_gb: 6, cores: 4, disk_gb: 64, progress: 20,
                    detail: "Downloading Windows 11...", shared_dir: "/home/explorer/Windows",
                    remoteapp_enabled: false, remoteapp_pending: false, apps: []
                }
            },
            {
                name: "not-installed",
                summary: {
                    state: "not_installed", installed: false, detail: "", remoteapp_enabled: false, remoteapp_pending: false, apps: []
                }
            }
        ]
        property int current: 0
        onTriggered: {
            if (phase === 0) {
                Bar.SiteStyle.light = "THEME" === "light";
                Bar.SettingsPalette.themeBackground = host.background;
                Bar.SettingsPalette.themeForeground = host.foreground;
                Bar.SettingsPalette.select("theme", false);
                host.windowsSummary = states[current].summary;
                phase = 1;
                return;
            }
            const name = states[current].name;
            const find = function(item, target) {
                if (item.objectName === target) return item;
                for (const child of item.children || []) {
                    const hit = find(child, target);
                    if (hit) return hit;
                }
                return null;
            };
            if (name === "installing") {
                const watch = find(surface, "windows-watch-installation");
                const progress = find(surface, "windows-install-progress");
                if (!watch || !watch.visible || !progress || !progress.visible) {
                    console.error("INSTALL_PROGRESS_MISSING");
                    Qt.exit(1);
                    return;
                }
            }
            if (name === "running-apps") {
                const list = find(surface, "windows-apps-list");
                if (!list || !list.visible || list.height < 100) {
                    console.error("APPS_LIST_MISSING", list ? list.height : -1);
                    Qt.exit(1);
                    return;
                }
            }
            surface.grabToImage(result => {
                if (!result.saveToFile("OUTPUT/THEME-" + name + ".png")) {
                    console.error("SAVE_FAILED");
                    Qt.exit(1);
                    return;
                }
                current++;
                if (current >= states.length) {
                    const home = Quickshell.env("HOME");
                    if (Eitr.Paths.tilde(home + "/Windows") !== "~/Windows"
                        || Eitr.Paths.tilde(home + "x/Windows") !== home + "x/Windows"
                        || Eitr.Paths.tilde("/srv/Windows") !== "/srv/Windows")
                        console.log("TILDE_WRONG " + Eitr.Paths.tilde(home + "/Windows"));
                    console.log("WINDOWS_APPS_RENDER_OK");
                    Qt.quit();
                } else {
                    phase = 0;
                }
            });
        }
    }
}
'''.replace("FOREGROUND", foreground).replace("BACKGROUND", background).replace("THEME", theme).replace("OUTPUT", str(output_dir))
                (folder / "fixture.qml").write_text(fixture, encoding="utf-8")
                code, output = render(folder / "fixture.qml", render_environment(folder, (800, 680)), 25)
                self.assertEqual(code, 0, output)
                self.assertIn("WINDOWS_APPS_RENDER_OK", output)
                self.assertNotIn("TILDE_WRONG", output)
                for diagnostic in ("TypeError:", "ReferenceError:", "Unable to assign", "Binding loop", "Error:"):
                    self.assertNotIn(diagnostic, output)
                for state_name in ("running-apps", "remoteapp-disabled", "stopped", "installing", "not-installed"):
                    self.assertTrue((output_dir / f"{theme}-{state_name}.png").is_file(), state_name)


if __name__ == "__main__":
    unittest.main()
