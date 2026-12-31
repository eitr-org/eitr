import ".."
import QtQuick
import QtQuick.Window
import QtQuick.Controls.Basic
import Quickshell
import Quickshell.Io
import Eitr as Eitr
import "../PanelStyle.js" as PanelStyle
import "../JsonState.js" as JsonState

Flickable {
    id: hostView
    objectName: "settings-system-page"
    required property string page
    required property string title
    required property color foreground
    required property color background
    required property color accent
    property string tab: ""
    signal tabRequested(string value)
    property bool active: false
    property bool live: true
    property var checks: []
    property string checkError: ""
    property string channel: ""
    property var accountPicture: (DesktopData.topics["account.picture"] || {}).data || ({})
    property var updates: DesktopData.topics["updates.status"] || ({})
    property var backupStatus: ({hasBackup: false, lastBackup: null, lastBackupExists: false, lastRestore: null, undoPoints: []})
    property string backupError: ""
    property var windowsSummary: ({state: "not_installed", installed: false, detail: "", remoteapp_enabled: false, remoteapp_pending: false, enable_script: "", apps: []})
    property string windowsError: ""
    property bool windowsBusy: windowsActionProcess.running
    property bool windowsRefreshing: false
    function refreshWindowsSummary() {
        if (live && !windowsQueryProcess.running)
            windowsQueryProcess.running = true;
    }
    function runWindowsDesktop() {
        if (!live)
            return;
        windowsError = "";
        Quickshell.execDetached(["eitr-windows", "desktop"]);
    }
    function runWindowsAction(arguments, isRefresh) {
        if (!live || windowsActionProcess.running)
            return;
        windowsError = "";
        windowsRefreshing = !!isRefresh;
        windowsActionProcess.command = ["eitr-windows"].concat(arguments);
        windowsActionProcess.running = true;
    }
    function dismiss() {
        if (page === "user" && pageLoader.item && pageLoader.item.managementSheet.opened) { pageLoader.item.managementSheet.close(); return true; }
        if (removeSheet && removeSheet.opened) { removeSheet.close(); return true; }
        if (!(pictureSheet && pictureSheet.opened))
            return false;
        profileEditor.cancel();
        return true;
    }
    // Change picture: the desktop portal's file chooser (xdg-desktop-portal-gtk), then the
    // crop editor in a sheet over the window. The chooser waits for the person, so it runs
    // here rather than under the data broker's action deadline.
    function choosePicture() {
        if (!live || chooser.running || profileEditor.busy)
            return;
        profileEditor.error = "";
        chooser.running = true;
    }
    function pictureChosen(path) {
        pictureSheet.open();
        profileEditor.edit(path);
    }
    Process {
        id: chooser
        objectName: "settings-picture-chooser"
        command: ["python3", Eitr.Paths.library("eitr_avatar.py"), "choose", Eitr.I18n.tr("Choose a picture") + " · Eitr"]
        stdout: StdioCollector { id: chooserOutput }
        onExited: function(code) {
            let reply = null;
            try { reply = JSON.parse(chooserOutput.text); } catch (error) { reply = null; }
            if (!reply || !reply.ok) profileEditor.error = reply && reply.error ? reply.error : Eitr.I18n.tr("The file chooser is not available");
            else if (reply.result && reply.result.path) hostView.pictureChosen(reply.result.path);
        }
    }
    Timer {
        interval: 120000
        running: check.running
        onTriggered: {
            check.running = false;
            hostView.checkError = Eitr.I18n.tr("Check timed out");
        }
    }
    readonly property var items: helper.summary.items || []
    readonly property var matches: items.filter(entry => (!entry.tab || entry.tab === tab)
        && [entry.group || "", entry.title, entry.detail].join(" ").toLocaleLowerCase().includes(shortcutQuery.trim().toLocaleLowerCase()))
    contentHeight: content.implicitHeight + 18
    boundsBehavior: Flickable.StopAtBounds
    clip: true
    ScrollBar.vertical: ScrollBar {
        policy: ScrollBar.AsNeeded
    }
    function demand() {
        DesktopData.releaseOwner(hostView);
        if (!active || !live)
            return;
        if (page === "user")
            DesktopData.observe("account.picture", hostView);
        if (page === "updates") {
            DesktopData.observe("updates.status", hostView);
            channelQuery.running = true;
        }
        if (page === "backup")
            backupQueryProcess.running = true;
        if (page === "windows-vm")
            windowsQueryProcess.running = true;
    }
    onActiveChanged: demand()
    onPageChanged: {
        helper.summary = {
            items: []
        };
        contentY = 0;
        shortcutQuery = "";
        if ((pictureSheet && pictureSheet.opened))
            profileEditor.cancel();
        Qt.callLater(demand);
    }
    Component.onDestruction: DesktopData.releaseOwner(hostView)
    property string shortcutQuery: ""
    readonly property var pictureSheet: page === "user" && pageLoader.item ? pageLoader.item.pictureSheet : null
    readonly property var profileEditor: page === "user" && pageLoader.item ? pageLoader.item.profileEditor : null
    readonly property var removeSheet: page === "user" && pageLoader.item ? pageLoader.item.removeSheet : null
    signal pageRequested(string page)
    function runControl(entry, selection) {
        if (!live) return;
        if (entry.command) Quickshell.execDetached(entry.command);
        else if (entry.page) pageRequested(entry.page);
        else action(entry.actionMenu, entry.actionTitle || entry.title);
    }
    function action(menu, title) {
        if (live)
            Quickshell.execDetached(["python3", Eitr.Paths.code("quickshell/desktop-bar/scripts/menu-action.py"), menu, title]);
    }
    Connections {
        target: hostView.Window.window
        function onActiveChanged() {
            if (hostView.Window.window.active && hostView.page === "user") helper.refresh();
            if (hostView.live && hostView.Window.window.active && hostView.page === "backup") backupQueryProcess.running = true;
            if (hostView.live && hostView.Window.window.active && hostView.page === "windows-vm") hostView.refreshWindowsSummary();
        }
    }
    SettingsHelper {
        id: helper
        objectName: "settings-system-helper"
        active: hostView.active && ["user", "security", "assistant", "about"].includes(hostView.page)
        live: hostView.live
        script: Eitr.Paths.code("quickshell/desktop-bar/scripts/settings-system.py")
        summaryArguments: [hostView.page === "assistant" ? "assistants" : hostView.page]
        summary: ({
                items: []
            })
        schema: ({
                items: "array"
            })
    }
    SettingsHelper {
        id: defaults
        objectName: "settings-default-apps-helper"
        active: hostView.active && hostView.page === "default-apps"
        live: hostView.live
        script: Eitr.Paths.code("quickshell/desktop-bar/scripts/default-apps.py")
        schema: ({
                items: "array"
            })
        summary: ({
                items: []
            })
    }
    PreferenceWatch {
        path: hostView.active && hostView.live && hostView.page === "updates" ? "/etc/pacman.conf" : ""
        onChanged: if (hostView.active && hostView.live && hostView.page === "updates" && !channelQuery.running)
            channelQuery.running = true
    }
    Process {
        id: channelQuery
        command: ["/usr/lib/eitr/eitr-system", "channel-status"]
        stdout: StdioCollector {
            id: channelOutput
        }
        onExited: function (code) {
            hostView.channel = code === 0 ? channelOutput.text.trim() : "";
        }
    }
    Process {
        id: check
        command: ["eitr", "check", "--json"]
        stdout: StdioCollector {
            id: checkOutput
        }
        onExited: function (code) {
            const result = JsonState.parse(checkOutput.text, code, {
                checks: "array"
            });
            hostView.checkError = result.ok ? "" : result.error;
            if (result.ok)
                hostView.checks = result.data.checks;
        }
    }
    Process {
        id: backupQueryProcess
        command: ["python3", Eitr.Paths.library("eitr_backup/cli.py"), "status", "--json"]
        stdout: StdioCollector {
            id: backupOutput
        }
        onExited: function (code) {
            const result = JsonState.parse(backupOutput.text, code, {
                hasBackup: "boolean",
                undoPoints: "array"
            });
            hostView.backupError = result.ok ? "" : result.error;
            if (result.ok)
                hostView.backupStatus = result.data;
        }
    }
    Process {
        id: windowsQueryProcess
        command: ["eitr-windows", "apps", "summary", "--json"]
        stdout: StdioCollector {
            id: windowsOutput
        }
        onExited: function (code) {
            const result = JsonState.parse(windowsOutput.text, code, {
                state: "string",
                installed: "boolean",
                apps: "array"
            });
            if (result.ok) {
                hostView.windowsSummary = result.data;
            } else {
                hostView.windowsError = result.error;
            }
        }
    }
    // A stalled eitr-windows call must not leave the page busy for good.
    Timer {
        interval: 30000
        running: windowsQueryProcess.running
        onTriggered: {
            windowsQueryProcess.running = false;
            hostView.windowsError = Eitr.I18n.tr("Windows did not answer in time.");
        }
    }
    Timer {
        interval: 600000
        running: windowsActionProcess.running
        onTriggered: {
            windowsActionProcess.running = false;
            hostView.windowsError = Eitr.I18n.tr("Windows did not answer in time.");
        }
    }
    Process {
        id: windowsActionProcess
        stderr: StdioCollector {
            id: windowsActionStderr
        }
        onExited: function (code) {
            hostView.windowsRefreshing = false;
            hostView.windowsError = code === 0 ? "" : (windowsActionStderr.text.trim() || Eitr.I18n.tr("Windows action failed."));
            hostView.refreshWindowsSummary();
        }
    }
    component Label: Text {
        width: parent.width
        color: hostView.foreground
        font.family: DesktopFonts.family
        font.pixelSize: PanelStyle.bodySize
        wrapMode: Text.WordWrap
    }
    property alias helper: helper
    property alias defaults: defaults
    property alias check: check
    property alias chooser: chooser
    property alias backupQuery: backupQueryProcess
    Component { id: windowrulesComponent; SettingsWindowRulesPage { context: hostView } }
    Component { id: keybindsComponent; SettingsKeybindsPage { context: hostView } }
    Component { id: defaultappsComponent; SettingsDefaultAppsPage { context: hostView } }
    Component { id: windowsvmComponent; SettingsWindowsVmPage { context: hostView } }
    Component { id: userComponent; SettingsUserPage { context: hostView } }
    Component { id: securityComponent; SettingsSecurityPage { context: hostView } }
    Component { id: assistantsComponent; SettingsAssistantPage { context: hostView } }
    Component { id: updatesComponent; SettingsUpdatesPage { context: hostView } }
    Component { id: backupComponent; SettingsBackupPage { context: hostView } }
    Component { id: checkpcComponent; SettingsCheckPage { context: hostView } }
    Component { id: aboutComponent; SettingsAboutPage { context: hostView } }
    Column {
        id: content
        width: hostView.width
        spacing: 12
        SettingsPageHeader {
            page: hostView.page; foreground: hostView.foreground
            // One button for the whole Users page, beside its title rather than in a row.
            PanelButton {
                objectName: "settings-create-user"
                visible: hostView.page === "user" && (hostView.tab !== "manage" || helper.summary.administrator !== true)
                width: 160
                foreground: hostView.foreground
                text: Eitr.I18n.tr("Create User…")
                onClicked: hostView.action("users", "Create User…")
            }
        }
        Loader {
            id: pageLoader
            width: parent.width
            height: item ? item.implicitHeight : 0
            sourceComponent: ({"window-rules": windowrulesComponent, "keybinds": keybindsComponent, "default-apps": defaultappsComponent, "windows-vm": windowsvmComponent, "user": userComponent, "security": securityComponent, "assistant": assistantsComponent, "updates": updatesComponent, "backup": backupComponent, "check-pc": checkpcComponent, "about": aboutComponent})[hostView.page] || null
        }
        Label {
            visible: helper.active && helper.error !== ""
            text: helper.error
        }
        Label {
            visible: defaults.active && defaults.error !== ""
            text: defaults.error
        }
        PanelButton {
            objectName: "settings-page-handbook"
            width: 160
            text: Eitr.I18n.tr("Learn more")
            foreground: hostView.foreground
            onClicked: if (hostView.live)
                Quickshell.execDetached(["bash", Eitr.Paths.code("quickshell/desktop-bar/scripts/handbook.sh"), "open", hostView.page === "keybinds" ? "shortcuts" : hostView.page === "windows-vm" ? "apps" : hostView.page === "security" || hostView.page === "user" ? "security" : hostView.page === "updates" || hostView.page === "check-pc" ? "maintenance" : hostView.page === "backup" ? "backup-restore" : hostView.page === "about" ? "information" : hostView.page === "assistant" ? "development" : "control-center"])
        }
    }
}
