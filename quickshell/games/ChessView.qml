pragma ComponentBehavior: Bound
import QtQuick
import Quickshell.Io
import Eitr as Eitr
import "Chess.js" as Chess
import "../desktop-bar/PanelStyle.js" as Style

Duel {
    id: match
    chess: true
    checkSquare: boardState && boardState.check ? boardState.board.indexOf(boardState.turn>0 ? "K" : "k") : -1
    message: boardState && boardState.check ? Eitr.I18n.tr("Check") : ""
    targets: boardState && path.length ? boardState.moves.filter(move => move.from===path[0]).map(move => move.to) : []
    onRestart: boardState = Chess.initial()
    onSelected: pos => {
        if (targets.includes(pos)) {
            const moves = boardState.moves.filter(move => move.from===path[0] && move.to===pos)
            if (moves.length>1) { promotions = moves; app.forceActiveFocus() }
            else commit(Chess.play(boardState,moves[0]))
        } else path = path[0]===pos || Chess.side(boardState.board[pos])!==boardState.turn ? [] : [pos]
    }
    onPromote: index => commit(Chess.play(boardState,promotions[index]))
    onRequestMove: if (engine.item) engine.item.search()
    onGenerationChanged: {
        // Retire the old pipe as well as the board when a search is cancelled.
        engine.sourceComponent = null
        engine.sourceComponent = stockfish
    }
    Loader {
        id: engine
        active: match.generation>0 && match.computer && !match.app.result && !match.unavailable
        sourceComponent: stockfish
    }
    Component {
        id: stockfish
        Process {
            id: process
            property bool ready: false
            property bool busy: false
            property int ticket: -1
            command: ["sh","-c","exec stockfish"]
            running: true
            stdinEnabled: true
            function search() {
                if (!ready || busy || !match.thinking || ticket!==match.generation) return
                busy = true
                write(Chess.search(match.boardState,match.app.level))
                watchdog.restart()
            }
            onStarted: {
                ticket = match.generation
                write("uci\n")
                watchdog.restart()
            }
            property Timer watchdog: Timer { interval: 6000; onTriggered: match.unavailable = true }
            stdout: SplitParser {
                onRead: line => {
                    if (process.ticket!==match.generation) return
                    if (line==="uciok") process.write(Chess.settings(match.app.level)+"ucinewgame\nisready\n")
                    else if (line==="readyok") {
                        process.ready = true
                        process.watchdog.stop()
                        process.search()
                    } else if (line.startsWith("bestmove ") && process.busy && match.thinking) {
                        process.watchdog.stop()
                        process.busy = false
                        const move = Chess.reply(match.boardState,line,match.app.level)
                        if (move) match.commit(Chess.play(match.boardState,move))
                        else match.unavailable = true
                    }
                }
            }
            onExited: if (process.ticket===match.generation && match.computer && !match.app.result) match.unavailable = true
            Component.onDestruction: if (running) write("quit\n")
        }
    }
    details: Component {
        Item {
            objectName: "capturedRows"
            height: 48
            GameLabel {
                id: caption
                app: match.app; text: Eitr.I18n.tr("Captured"); opacity: Style.secondaryTextOpacity
                height: 24
            }
            Column {
                anchors.left: caption.right; anchors.leftMargin: 6; anchors.right: parent.right
                Repeater {
                    model: [1,-1]
                    Row {
                        id: group
                        required property int modelData
                        readonly property var taken: match.boardState?.captured.filter(piece => Chess.side(piece)===modelData) || []
                        visible: taken.length>0
                        height: 24
                        spacing: Math.min(0,(parent.width-24*taken.length)/Math.max(1,taken.length-1))
                        Repeater {
                            model: group.taken
                            ChessPiece {
                                required property string modelData
                                objectName: "capturedPiece"
                                code: modelData; width: 24; height: 24
                            }
                        }
                    }
                }
            }
        }
    }
    Rectangle {
        visible: match.modal; anchors.fill: parent
        color: Qt.alpha(match.darkTheme ? match.app.background : match.app.foreground, 0.34)
        MouseArea { anchors.fill: parent }
        Rectangle {
            anchors.centerIn: parent
            width: 392; height: 164; radius: match.app.radius
            color: match.app.background; border.width: 2; border.color: match.app.accent
            GameLabel {
                app: match.app; anchors.horizontalCenter: parent.horizontalCenter; y: 20
                text: Eitr.I18n.tr("Promote pawn"); font.bold: true; font.pixelSize: Style.headingSize
            }
            Row {
                anchors.horizontalCenter: parent.horizontalCenter; y: 59; spacing: 8
                Repeater {
                    model: match.promotions
                    GameButton {
                        required property int index
                        required property var modelData
                        app: match.app; width: 80; height: 80; text: ""
                        onClicked: match.promote(index)
                        ChessPiece {
                            anchors.centerIn: parent; width: 68; height: width
                            code: match.boardState.turn>0 ? parent.modelData.promote.toUpperCase() : parent.modelData.promote
                        }
                    }
                }
            }
        }
    }
}
