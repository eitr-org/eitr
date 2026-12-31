import QtQuick
import Eitr as Eitr
import Quickshell
import Quickshell.Io

// The Windows window (SUPER+Space > Windows): the state of the Windows VM and its
// actions. Status comes from `eitr-windows status --json` while the window is open;
// setup, resources, reinstall and remove run in a task terminal with their own
// reviews and confirmations, and Open hands over to `eitr-windows desktop`.
ShellRoot {
    id: root
    Component.onCompleted: Quickshell.watchFiles = Quickshell.env("EITR_LIVE_RELOAD") === "1"

    function terminal(command) {
        Quickshell.execDetached([Eitr.Paths.code("walker/bin/menu-path/kitty"), "--class", "eitr-software", "-e", "python3",
            Eitr.Paths.code("walker/scripts/actions/task-terminal.py"), "eitr-windows", command])
        Qt.quit()
    }

    Process {
        running: true
        command: ["python3", Eitr.Paths.code("quickshell/calculator/theme.py")]
        stdout: StdioCollector { id: theme }
        onExited: code => {
            if (code !== 0) return
            const value = JSON.parse(theme.text)
            view.background = value.background
            view.foreground = value.foreground
            view.accent = value.accent
            view.alert = value.alert
            view.family = value.font
            view.scaleFactor = value.cornerScale || 1
        }
    }
    Process {
        id: statusReader
        running: true
        command: ["eitr-windows", "status", "--json"]
        stdout: StdioCollector { id: report }
        onExited: code => {
            if (code === 0) {
                try {
                    const value = JSON.parse(report.text)
                    view.status = value
                    if (view.stopping && !["running", "starting", "installing"].includes(value.state)) {
                        view.stopping = false
                        stopLimit.stop()
                    }
                } catch (error) { console.warn("eitr-windows status:", error) }
            } else {
                view.status = Object.assign({}, view.status || {installed: false},
                    {state: "error", unknown: true, detail: Eitr.I18n.tr("Could not read the Windows status.")})
            }
            refresh.restart()
        }
    }
    Timer {
        id: refresh
        interval: 3000
        onTriggered: if (window.visible && !statusReader.running) statusReader.running = true
    }
    // Stop runs detached so closing the window cannot interrupt it; the window waits
    // for the status to stop reporting a running Windows (compose allows it two minutes).
    Timer {
        id: stopLimit
        interval: 150000
        onTriggered: {
            view.stopping = false
            view.stopFailed = true
        }
    }
    IpcHandler {
        target: "windowsvm"
        function show(): void {
            window.visible = true
            view.Window.window.requestActivate()
        }
    }
    FloatingWindow {
        id: window
        title: "Eitr Windows"
        visible: true
        implicitWidth: 420
        implicitHeight: 520
        color: view.background
        onVisibleChanged: if (!visible) Qt.quit()

        Eitr.WindowsVmView {
            id: view
            anchors.fill: parent
            onCloseRequested: Qt.quit()
            onOpenRequested: {
                Quickshell.execDetached(["eitr-windows", "desktop"])
                Qt.quit()
            }
            onWatchRequested: {
                Quickshell.execDetached(["eitr-windows", "watch"])
                Qt.quit()
            }
            onAppsRequested: {
                Quickshell.execDetached(["eitr-shell", "desktop-bar", "ipc", "call", "--", "settings", "show", "windows-vm"])
                Qt.quit()
            }
            onRefreshRequested: if (!statusReader.running) statusReader.running = true
            onSetupRequested: root.terminal("install")
            onTaskRequested: command => root.terminal(command)
            onStopRequested: {
                view.stopping = true
                view.stopFailed = false
                stopLimit.restart()
                Quickshell.execDetached(["eitr-windows", "stop"])
            }
        }
    }
}
