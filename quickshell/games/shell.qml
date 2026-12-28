import QtQuick
import Eitr as Eitr
import Quickshell
import Quickshell.Io

ShellRoot {
    id: root
    Component.onCompleted: {
        Quickshell.watchFiles = Quickshell.env("EITR_LIVE_RELOAD") === "1"
        root.enqueue(["load"])
    }
    property int requested: view.ids.indexOf(Quickshell.env("EITR_GAME"))
    property bool ready: false
    property bool closing: false
    property var pending: []
    property var current: null
    function close() {
        if (closing) return
        view.flush()
        closing = true
        window.visible = false
        if (!current) Qt.quit()
    }
    function enqueue(args, body) {
        pending.push({args,body})
        if (!current) readNext()
    }
    function readNext() {
        if (!pending.length) {
            current = null
            if (closing) Qt.quit()
            return
        }
        current = pending.shift()
        scores.command = ["python3", Eitr.Paths.code("quickshell/games/records.py")].concat(current.args)
        scores.stdinEnabled = current.body !== undefined
        scores.running = true
    }
    Process {
        id: scores
        stdout: StdioCollector { id: saved }
        onStarted: {
            if (stdinEnabled) {
                write(root.current.body)
                stdinEnabled = false
            }
        }
        onExited: code => {
            view.saveError = code!==0
            if (root.current.args[0]==="load") {
                if (!code) {
                    const data = JSON.parse(saved.text)
                    view.records = data.records
                    view.saves = data.games
                }
                root.ready = true
                if (!root.closing) view.show(root.requested)
            } else if (!code && root.current.args[0]!=="save") view.records = JSON.parse(saved.text)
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
            if (root.closing) return
            root.requested = view.ids.indexOf(name)
            if (root.ready) view.show(root.requested)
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
        onVisibleChanged: if (!visible) root.close()
        Eitr.GamesView {
            id: view
            anchors.fill: parent
            enabled: root.ready && !root.closing
            onCloseRequested: root.close()
            onSave: (name, data) => root.enqueue(["save",name],data)
            onRecord: (name,level,outcome,seconds,points) => root.enqueue([name,String(level),outcome,String(seconds),String(points)])
        }
    }
}
