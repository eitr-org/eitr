import ".."
import QtQuick
import Eitr as Eitr
import "../PanelStyle.js" as PanelStyle

// Apps section for Settings > Windows VM: RemoteApp enablement, app discovery refresh
// and per-app "Show in launcher" switches using WiFi row metrics.
ControlCard {
    id: card
    objectName: "settings-windows-apps-card"
    required property color accent
    property var summary: ({
        state: "not_installed",
        installed: false,
        detail: "",
        remoteapp_enabled: false,
        remoteapp_pending: false,
        enable_script: "",
        apps: []
    })
    property bool busy: false
    property bool refreshing: false
    property string actionError: ""

    readonly property string vmState: summary && summary.state ? summary.state : "not_installed"
    readonly property bool installed: !!(summary && summary.installed)
    readonly property bool remoteappEnabled: !!(summary && summary.remoteapp_enabled)
    readonly property bool remoteappPending: !!(summary && summary.remoteapp_pending)
    readonly property var detectedApps: (summary && summary.apps) ? summary.apps : []
    readonly property bool readyForApps: installed && vmState !== "installing" && vmState !== "error"

    signal enableRequested()
    signal openDesktopRequested()
    signal startRequested()
    signal refreshRequested()
    signal checkRequested()
    signal toggleAppRequested(string appId, bool enabled)

    surface: SettingsPalette.surface
    line: SettingsPalette.line
    gold: SettingsInk.gold
    carved: true
    title: Eitr.I18n.tr("Apps")
    spacing: 10

    SettingsText {
        objectName: "windows-apps-not-installed"
        visible: !card.installed
        text: Eitr.I18n.tr("Set up Windows first to run single Windows programs as ordinary desktop windows.")
        color: Qt.alpha(card.foreground, PanelStyle.secondaryTextOpacity)
    }

    SettingsText {
        objectName: "windows-apps-installing"
        visible: card.installed && card.vmState === "installing"
        text: Eitr.I18n.tr("Windows is still installing. Windows apps become available once installation finishes.")
        color: Qt.alpha(card.foreground, PanelStyle.secondaryTextOpacity)
    }

    SettingsText {
        objectName: "windows-apps-error"
        visible: card.installed && card.vmState === "error"
        text: (card.summary && card.summary.detail) ? card.summary.detail : Eitr.I18n.tr("Windows is unavailable.")
        color: Qt.alpha(card.foreground, PanelStyle.secondaryTextOpacity)
    }

    ControlRow {
        objectName: "windows-apps-enable-row"
        visible: card.readyForApps && !card.remoteappEnabled
        SettingsTarget { objectName: "setting-windows-vm-enable-apps" }
        controlWidth: card.remoteappPending ? 260 : 190
        text: Eitr.I18n.tr("Enable Windows apps")
        description: card.remoteappPending
            ? Eitr.I18n.tr("Open File Explorer > This PC > Windows on <computer name>, double-click 'Enable Windows Apps.cmd', then check again.")
            : Eitr.I18n.tr("Allow single Windows programs to open as their own windows via RDP RemoteApp.")
        foreground: card.foreground
        Row {
            anchors.right: parent.right
            spacing: 8
            PanelButton {
                objectName: "windows-apps-enable-button"
                visible: !card.remoteappPending
                width: 190
                text: Eitr.I18n.tr("Enable Windows apps")
                foreground: card.foreground
                available: !card.busy
                onClicked: card.enableRequested()
            }
            PanelButton {
                objectName: "windows-apps-open-script-button"
                visible: card.remoteappPending
                width: 132
                text: Eitr.I18n.tr("Open Windows")
                foreground: card.foreground
                available: !card.busy
                onClicked: card.openDesktopRequested()
            }
            PanelButton {
                objectName: "windows-apps-check-button"
                visible: card.remoteappPending
                width: 118
                text: Eitr.I18n.tr("Check again")
                foreground: card.foreground
                available: !card.busy
                onClicked: card.checkRequested()
            }
        }
    }

    ControlRow {
        objectName: "windows-apps-refresh-row"
        visible: card.readyForApps && card.remoteappEnabled
        SettingsTarget { objectName: "setting-windows-vm-apps-refresh" }
        controlWidth: 168
        text: Eitr.I18n.tr("Refresh apps")
        description: card.vmState === "stopped"
            ? Eitr.I18n.tr("Windows is stopped. Start Windows to scan for installed programs.")
            : card.vmState === "starting"
            ? Eitr.I18n.tr("Waiting for Windows to finish starting before scanning.")
            : Eitr.I18n.tr("Scan Windows for installed programs and icons, then choose which show in the launcher.")
        foreground: card.foreground
        Row {
            anchors.right: parent.right
            spacing: 8
            PanelButton {
                objectName: "windows-apps-start-button"
                visible: card.vmState === "stopped"
                width: 156
                text: Eitr.I18n.tr("Start Windows")
                foreground: card.foreground
                available: !card.busy
                onClicked: card.startRequested()
            }
            PanelButton {
                objectName: "windows-apps-refresh-button"
                visible: card.vmState !== "stopped"
                width: 156
                text: card.refreshing ? Eitr.I18n.tr("Refreshing…") : Eitr.I18n.tr("Refresh apps")
                foreground: card.foreground
                available: card.vmState === "running" && !card.busy && !card.refreshing
                onClicked: card.refreshRequested()
            }
        }
    }

    SettingsText {
        objectName: "windows-apps-action-error"
        visible: card.actionError !== ""
        text: card.actionError
        font.pixelSize: PanelStyle.captionSize
        color: Qt.alpha(card.foreground, PanelStyle.secondaryTextOpacity)
    }

    SettingsText {
        objectName: "windows-apps-empty"
        visible: card.readyForApps && card.remoteappEnabled && card.detectedApps.length === 0
        text: Eitr.I18n.tr("No Windows apps found yet. Click Refresh apps while Windows is running.")
        font.pixelSize: PanelStyle.captionSize
        color: Qt.alpha(card.foreground, PanelStyle.secondaryTextOpacity)
    }

    Column {
        objectName: "windows-apps-list"
        visible: card.readyForApps && card.remoteappEnabled && card.detectedApps.length > 0
        width: parent.width
        spacing: PanelStyle.selectionRowGap

        Repeater {
            model: card.detectedApps
            WindowsAppRow {
                id: appRow
                width: parent ? parent.width : 0
                foreground: card.foreground
                accent: card.accent
                busy: card.busy || card.refreshing
                onToggled: checked => card.toggleAppRequested(appRow.modelData.id, checked)
            }
        }
    }
}
