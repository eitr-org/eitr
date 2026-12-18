import QtQuick
import Eitr as Eitr
import Quickshell
import Quickshell.Io

ShellRoot {
    id: root
    Component.onCompleted: {
        Quickshell.watchFiles = Quickshell.env("EITR_LIVE_RELOAD") === "1"
        view.show(view.ids.indexOf(Quickshell.env("EITR_GAME")))
        root.enqueue([])
    }
    property var pending: []
    function enqueue(args) {
        pending.push(args)
        if (!scores.running) readNext()
    }
    function readNext() {
        if (!pending.length) return
        scores.command = ["python3", Eitr.Paths.code("quickshell/games/records.py")].concat(pending.shift())
        scores.running = true
    }
    Process {
        id: scores
        stdout: StdioCollector { id: saved }
        onExited: code => {
            view.saveError = code!==0
            if (!code) view.records = JSON.parse(saved.text)
            root.readNext()
        }
    }
    Process {
        running: true
        command: ["python3", Eitr.Paths.code("quickshell/calculator/theme.py")]
        stdout: StdioCollector { id: theme }
        onExited: code => {
            if (code!==0) return
            const value = JSON.parse(theme.text)
            view.background = value.background
            view.foreground = value.foreground
            view.accent = value.accent
            view.alert = value.alert
            view.family = value.font
            view.scaleFactor = value.cornerScale
        }
    }
    IpcHandler {
        target: "games"
        function show(name: string): void {
            view.show(view.ids.indexOf(name))
            window.visible = true
            view.Window.window.requestActivate()
        }
    }
    FloatingWindow {
        id: window
        title: "Eitr Games"
        visible: true
        implicitWidth: 1024
        implicitHeight: 792
        color: view.background
        onVisibleChanged: if (!visible) Qt.quit()
        Eitr.GamesView {
            id: view
            anchors.fill: parent
            onCloseRequested: Qt.quit()
            onRecord: (name,level,outcome,seconds,points) => root.enqueue([name,String(level),outcome,String(seconds),String(points)])
        }
    }
}
