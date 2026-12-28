pragma ComponentBehavior: Bound
import QtQuick
import Quickshell.Io
import Eitr as Eitr
import "Go.js" as Go

Duel {
    id: match
    property bool chinese: false
    property int sizeChoice: 9
    property string errorText: ""
    columns: sizeChoice
    startCell: Math.floor(total/2)
    intersections: true
    discs: true
    autoFlip: false
    human: -1
    missing: Eitr.I18n.tr("GNU Go unavailable")
    review: !!boardState && !!boardState.review
    message: review ? Eitr.I18n.tr("Mark dead groups, then score") : errorText ||
        (boardState && boardState.passes ? Eitr.I18n.tr("Opponent passed") : "")
    dead: boardState ? boardState.dead : []
    territory: boardState && boardState.territory || []
    onRestart: {
        errorText = ""
        boardState = Go.initial(columns,chinese,app.level,computer)
    }
    onGenerationChanged: {
        engine.sourceComponent = null
        Qt.callLater(reconnect)
    }
    function reconnect() { if (computer && !app.result) engine.sourceComponent = gtp }
    onRequestMove: if (engine.item) engine.item.search()
    soundFor: (previous,next) => next.captured[0]+next.captured[1]>previous.captured[0]+previous.captured[1] ?
        "capture" : "stone"
    placeable: pos => !!boardState && (review ? boardState.board[pos]!==0 : boardState.board[pos]===0)
    onSelected: pos => {
        if (review) { boardState = Go.mark(boardState,pos); return }
        const next = Go.play(boardState,pos)
        if (next===boardState) { errorText = Eitr.I18n.tr("Illegal move"); return }
        errorText = ""
        commit(next)
    }
    Loader {
        id: engine
        active: match.computer && !match.unavailable && !match.app.result && !match.review
    }
    Component {
        id: gtp
        Process {
            id: process
            property int ticket: -1
            property int sent: 0
            property int sequence: 0
            property int pending: -1
            command: Go.engine(match.app.level,match.chinese)
            running: true
            stdinEnabled: true
            function send(command) {
                write(String(++sequence)+" "+command+"\n")
                watchdog.restart()
                return sequence
            }
            onStarted: {
                ticket = match.generation
                for (const command of Go.setupCommands(match.boardState)) send(command)
                sent = match.boardState.line.length
                search()
            }
            function search() {
                if (ticket!==match.generation || !match.thinking || pending>=0) return
                while (sent<match.boardState.line.length) send(match.boardState.line[sent++])
                pending = send("genmove "+Go.color(match.boardState.turn))
            }
            property Timer watchdog: Timer { interval: 45000; onTriggered: match.unavailable = true }
            stdout: SplitParser {
                onRead: chunk => {
                    if (process.ticket!==match.generation) return
                    for (const raw of chunk.split(/\r?\n/)) {
                        const line = raw.trim()
                        if (!line) continue
                        if (line.startsWith("?")) { match.unavailable = true; return }
                        const response = /^=(\d+)\s*(.*)$/.exec(line)
                        if (!response) continue
                        const number = Number(response[1])
                        if (number===process.sequence) process.watchdog.stop()
                        if (number!==process.pending || !match.thinking) continue
                        process.pending = -1
                        const next = Go.reply(match.boardState,response[2])
                        if (next===match.boardState) { match.unavailable = true; return }
                        process.sent = next.line.length
                        match.commit(next)
                    }
                }
            }
            onExited: if (ticket===match.generation && match.computer && !match.app.result && !match.review) match.unavailable = true
            Component.onDestruction: if (running) write("quit\n")
        }
    }
    metrics: boardState ? [Eitr.I18n.tr("Handicap"), boardState.setup.length,
        Eitr.I18n.tr("Komi"), boardState.komi] : []
    // The Go model stores Black first.
    sideMetrics: !boardState ? [] : [Eitr.I18n.tr("Captures"), boardState.captured[1], boardState.captured[0]]
        .concat(boardState.totals ? [Eitr.I18n.tr("Score"), boardState.totals[1], boardState.totals[0]] : [])
    actions: Component {
        GameAction {
            leadingIcon: ""
            app: match.app; width: parent.width
            text: match.review ? Eitr.I18n.tr("Score") : Eitr.I18n.tr("Pass")
            available: !match.thinking && !match.app.result && !match.unavailable
            onClicked: {
                if (match.review) {
                    match.boardState = Go.finish(match.boardState)
                    match.end(match.boardState.result)
                } else match.pick(-1)
            }
        }
    }
}
