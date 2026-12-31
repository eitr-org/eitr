pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr
import "../games" as Games
import "../desktop-bar/PanelStyle.js" as Style

// The Windows window's face: state, resources and the actions for the one Windows
// install. shell.qml reads `eitr-windows status --json` into `status` and runs the
// actions; tests render this offscreen with a fixed status.
Item {
    id: view
    property color background: "#0a0b12"
    property color foreground: "#e4dcd2"
    property color accent: "#2bb87a"
    property color alert: "#dd777c"
    property string family: Style.fontFamily
    property real scaleFactor: 1
    readonly property bool compact: false
    // null until the first status arrives.
    property var status: null
    // Set while a Stop is under way; cleared by the first status that is no longer running.
    property bool stopping: false
    property bool stopFailed: false
    readonly property string vmState: status ? status.state : ""
    readonly property bool installed: !!status && status.installed
    // Setup is offered only when the helper confirmed there is no Windows; `unknown`
    // marks a status command that failed, as opposed to a Windows in an error state.
    readonly property bool absent: vmState === "not_installed"
    readonly property bool failed: !!status && !!status.unknown
    readonly property bool active: vmState === "running" || vmState === "starting"
    readonly property var labels: ({
        running: Eitr.I18n.tr("Running"), stopped: Eitr.I18n.tr("Stopped"), starting: Eitr.I18n.tr("Starting"),
        installing: Eitr.I18n.tr("Installing"), error: Eitr.I18n.tr("Error"), not_installed: Eitr.I18n.tr("Not installed")
    })
    readonly property string stateText: stopping ? Eitr.I18n.tr("Stopping…") : status ? (labels[vmState] || vmState) : Eitr.I18n.tr("Checking…")
    readonly property string detail: stopFailed ? Eitr.I18n.tr("Windows did not stop. Try again, or shut it down from inside Windows.")
        : !status ? "" : vmState === "installing" && status.progress !== null && status.progress !== undefined
        ? status.progress + "%" + (status.detail ? "  " + status.detail : "") : (status.detail || "")
    signal openRequested()
    signal watchRequested()
    signal appsRequested()
    signal refreshRequested()
    signal setupRequested()
    signal stopRequested()
    signal taskRequested(string command)
    signal closeRequested()

    readonly property bool canManage: installed && !stopping && !failed
    function primary() {
        if (!status || stopping) return
        if (failed) refreshRequested()
        else if (vmState === "installing") watchRequested()
        else if (installed) openRequested()
        else if (absent) setupRequested()
    }

    // Keys reach this handler from whichever button has focus, so Tab never disables them.
    focus: true
    Keys.onPressed: event => {
        if (event.key === Qt.Key_Escape) view.closeRequested()
        else if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) view.primary()
        else if (event.key === Qt.Key_S && view.active && !view.stopping) view.stopRequested()
        else if (event.key === Qt.Key_R && view.canManage && view.vmState !== "installing") view.taskRequested("resources")
        else return
        event.accepted = true
    }

    Rectangle { anchors.fill: parent; color: view.background }

    Column {
        id: content
        anchors.fill: parent
        anchors.margins: 22
        spacing: 14

        Row {
            spacing: 14
            width: parent.width
            Text {
                text: "\u{F05B3}"
                color: view.accent
                font.family: Style.fontFamily
                font.pixelSize: 34
                anchors.verticalCenter: parent.verticalCenter
            }
            Column {
                spacing: 3
                anchors.verticalCenter: parent.verticalCenter
                Games.GameLabel {
                    app: view
                    text: "Windows"
                    font.pixelSize: Style.headingSize
                    font.bold: true
                }
                Row {
                    spacing: 7
                    Rectangle {
                        width: 8; height: 8; radius: 4
                        anchors.verticalCenter: parent.verticalCenter
                        color: view.vmState === "error" ? view.alert : view.active || view.vmState === "installing" ? view.accent
                            : Qt.alpha(view.foreground, 0.4)
                    }
                    Games.GameLabel {
                        app: view
                        text: view.stateText
                        opacity: Style.secondaryTextOpacity
                    }
                }
            }
        }

        Games.GameLabel {
            app: view
            visible: view.detail !== ""
            width: parent.width
            text: view.detail
            wrapMode: Text.Wrap
            maximumLineCount: 2
            elide: Text.ElideRight
            font.pixelSize: Style.captionSize
            color: view.vmState === "error" || view.stopFailed ? view.alert : view.foreground
            opacity: view.vmState === "error" || view.stopFailed ? 1 : Style.secondaryTextOpacity
        }

        // Installation progress, when the installer reports a percentage.
        Rectangle {
            objectName: "installProgress"
            readonly property real progress: view.vmState === "installing" && view.status.progress !== null
                && view.status.progress !== undefined ? view.status.progress / 100 : -1
            visible: progress >= 0
            width: parent.width; height: 4; radius: 2
            color: Qt.alpha(view.foreground, 0.12)
            Rectangle { width: parent.width * Math.max(0, parent.progress); height: parent.height; radius: 2; color: view.accent }
        }

        Rectangle { width: parent.width; height: 1; color: Qt.alpha(view.foreground, Style.dividerAlpha) }

        Column {
            width: parent.width
            spacing: 8
            visible: view.installed
            Repeater {
                model: view.installed ? [
                    [Eitr.I18n.tr("Memory"), view.status.ram_gb + " GB"],
                    [Eitr.I18n.tr("CPU cores"), String(view.status.cores)],
                    [Eitr.I18n.tr("Disk"), view.status.disk_gb + " GB"],
                    [Eitr.I18n.tr("Shared folder"), String(view.status.shared_dir).replace(/^\/home\/[^/]+/, "~")]
                ] : []
                Item {
                    id: metric
                    required property var modelData
                    width: parent.width
                    height: 20
                    Games.GameLabel { app: view; text: metric.modelData[0]; opacity: Style.secondaryTextOpacity }
                    Games.GameLabel {
                        app: view
                        anchors.right: parent.right
                        width: Math.min(implicitWidth, parent.width * 0.6)
                        horizontalAlignment: Text.AlignRight
                        elide: Text.ElideMiddle
                        text: metric.modelData[1]
                    }
                }
            }
        }
        Games.GameLabel {
            app: view
            visible: view.installed && !!view.status.pending && view.active
            width: parent.width
            wrapMode: Text.Wrap
            text: Eitr.I18n.tr("New resources are saved and apply when Windows next starts.")
            font.pixelSize: Style.captionSize
            color: view.accent
        }
        Games.GameLabel {
            app: view
            visible: view.absent
            width: parent.width
            wrapMode: Text.Wrap
            text: Eitr.I18n.tr("Windows runs in a virtual machine on this computer. Setup asks a few questions, then downloads and installs it in the background (20–40 minutes).")
            opacity: Style.secondaryTextOpacity
        }

        Rectangle {
            width: parent.width; height: 1
            visible: view.installed
            color: Qt.alpha(view.foreground, Style.dividerAlpha)
        }

        Column {
            width: parent.width
            spacing: 6
            Games.GameButton {
                app: view
                width: parent.width
                height: 38
                selected: true
                available: !!view.status && !view.stopping && (view.failed || view.installed || view.absent)
                leadingIcon: view.failed ? "\u{F0450}" : view.vmState === "installing" ? "\u{F0208}" : view.installed ? "\u{F040A}" : "\u{F01DA}"
                text: view.failed ? Eitr.I18n.tr("Check Again") : view.vmState === "installing" ? Eitr.I18n.tr("Watch Installation")
                    : view.installed ? Eitr.I18n.tr("Open Windows") : Eitr.I18n.tr("Set Up Windows")
                shortcut: "Enter"
                onClicked: view.primary()
            }
            Games.GameAction {
                app: view
                visible: view.active || view.stopping
                available: !view.stopping
                leadingIcon: "\u{F04DB}"
                text: Eitr.I18n.tr("Stop Windows")
                shortcut: "S"
                onClicked: view.stopRequested()
            }
            Games.GameAction {
                app: view
                visible: view.installed
                available: view.canManage
                leadingIcon: "\u{F003B}"
                text: Eitr.I18n.tr("Windows Apps")
                onClicked: view.appsRequested()
            }
            Games.GameAction {
                app: view
                visible: view.installed
                available: view.canManage && view.vmState !== "installing"
                leadingIcon: "\u{F035B}"
                text: Eitr.I18n.tr("Change Resources")
                shortcut: "R"
                onClicked: view.taskRequested("resources")
            }
            Games.GameAction {
                app: view
                visible: view.installed
                available: view.canManage
                leadingIcon: "\u{F0453}"
                text: Eitr.I18n.tr("Reinstall Windows")
                onClicked: view.taskRequested("reinstall")
            }
            Games.GameAction {
                app: view
                visible: view.installed
                available: view.canManage
                leadingIcon: "\u{F0A7A}"
                foreground: view.alert
                text: Eitr.I18n.tr("Remove Windows")
                onClicked: view.taskRequested("remove")
            }
        }
    }
}
