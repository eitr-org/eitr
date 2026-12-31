import ".."
import QtQuick
import Quickshell
import Eitr as Eitr
import "../PanelStyle.js" as PanelStyle

Column {
    id: page
    objectName: "settings-windows-vm-page"
    required property var context
    readonly property var view: context
    readonly property var summary: view.windowsSummary || ({
        state: "not_installed",
        installed: false,
        detail: "",
        remoteapp_enabled: false,
        remoteapp_pending: false,
        apps: []
    })
    readonly property string vmState: summary.state || "not_installed"
    readonly property bool installed: !!summary.installed
    readonly property bool active: vmState === "running" || vmState === "starting"
    readonly property bool installing: vmState === "installing"
    readonly property string progressText: {
        const detail = String(summary.detail || "");
        const progress = summary.progress;
        return progress !== null && progress !== undefined && !detail.includes(progress + "%") ? (progress + "%  " + detail).trim() : detail;
    }

    function stateLabel(code) {
        const labels = {
            running: Eitr.I18n.tr("Running"),
            stopped: Eitr.I18n.tr("Stopped"),
            starting: Eitr.I18n.tr("Starting"),
            installing: Eitr.I18n.tr("Installing"),
            error: Eitr.I18n.tr("Error"),
            not_installed: Eitr.I18n.tr("Not installed")
        };
        return labels[code] || code;
    }

    function openSetupTerminal() {
        if (!view.live)
            return;
        Quickshell.execDetached([
            Eitr.Paths.code("walker/bin/menu-path/kitty"),
            "--class", "eitr-software",
            "-e", "python3", Eitr.Paths.code("walker/scripts/actions/task-terminal.py"),
            "eitr-windows", "install"
        ]);
    }

    width: parent ? parent.width : 0
    spacing: 12

    // The page follows an installation or a start while it is on screen.
    Timer {
        interval: 5000
        repeat: true
        running: page.view.live && page.view.active && (page.installing || page.vmState === "starting")
        onTriggered: page.view.refreshWindowsSummary()
    }

    ControlCard {
        surface: SettingsPalette.surface
        line: SettingsPalette.line
        gold: SettingsInk.gold
        carved: true
        title: Eitr.I18n.tr("Windows VM")
        foreground: page.view.foreground
        width: parent.width
        spacing: 10

        ControlRow {
            controlWidth: page.active ? 260 : 168
            text: page.stateLabel(page.vmState)
            description: page.installed
                ? Eitr.I18n.tr("%1 GB RAM · %2 CPU cores · %3 GB disk", [page.summary.ram_gb || 0, page.summary.cores || 0, page.summary.disk_gb || 0])
                : Eitr.I18n.tr("Run Windows in a local virtual machine with a shared folder and app windows.")
            foreground: page.view.foreground
            Row {
                anchors.right: parent.right
                spacing: 8
                PanelButton {
                    visible: !page.installed
                    width: 156
                    text: Eitr.I18n.tr("Set Up Windows")
                    foreground: page.view.foreground
                    available: !page.view.windowsBusy
                    onClicked: page.openSetupTerminal()
                }
                PanelButton {
                    objectName: "windows-watch-installation"
                    visible: page.installing
                    width: 168
                    text: Eitr.I18n.tr("Watch Installation")
                    foreground: page.view.foreground
                    onClicked: if (page.view.live) Quickshell.execDetached(["eitr-windows", "watch"])
                }
                PanelButton {
                    visible: page.installed && !page.installing
                    width: 140
                    text: Eitr.I18n.tr("Open Windows")
                    foreground: page.view.foreground
                    available: !page.view.windowsBusy
                    onClicked: page.view.runWindowsDesktop()
                }
                PanelButton {
                    visible: page.active
                    width: 112
                    text: Eitr.I18n.tr("Stop")
                    foreground: page.view.foreground
                    available: !page.view.windowsBusy
                    onClicked: page.view.runWindowsAction(["stop"])
                }
            }
        }

        Row {
            objectName: "windows-install-progress"
            visible: page.installing
            width: parent.width
            spacing: 8
            SpinningGlyph {
                id: installSpinner
                anchors.verticalCenter: parent.verticalCenter
                glyph: "\u{F0450}"
                color: page.view.accent
                size: 16
                spinning: page.installing
            }
            SettingsText {
                anchors.verticalCenter: parent.verticalCenter
                width: parent.width - installSpinner.width - parent.spacing
                text: page.progressText || Eitr.I18n.tr("Downloading and installing Windows. This takes 20–40 minutes.")
            }
        }

        SettingsText {
            visible: page.installed && !!page.summary.shared_dir
            text: Eitr.I18n.tr("Shared folder: %1", [String(page.summary.shared_dir || "").replace(/^\/home\/[^/]+/, "~")])
            font.pixelSize: PanelStyle.captionSize
            color: Qt.alpha(page.view.foreground, PanelStyle.secondaryTextOpacity)
        }
    }

    SettingsWindowsAppsCard {
        width: parent.width
        foreground: page.view.foreground
        accent: page.view.accent
        summary: page.summary
        busy: page.view.windowsBusy
        refreshing: page.view.windowsRefreshing
        actionError: page.view.windowsError
        onEnableRequested: page.view.runWindowsAction(["apps", "enable", "--open"])
        onOpenDesktopRequested: page.view.runWindowsDesktop()
        onStartRequested: page.view.runWindowsAction(["start"])
        onRefreshRequested: page.view.runWindowsAction(["apps", "refresh"], true)
        onCheckRequested: page.view.refreshWindowsSummary()
        onToggleAppRequested: (appId, enabled) => page.view.runWindowsAction(["apps", enabled ? "show" : "hide", appId])
    }
}
