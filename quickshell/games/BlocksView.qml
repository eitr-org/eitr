pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr
import "Blocks.js" as Blocks

Arcade {
    id: game
    extraMetrics: boardState ? [Eitr.I18n.tr("Lines"), boardState.lines,
        Eitr.I18n.tr("Level"), Math.floor(boardState.lines/10)+1] : []
    readonly property var frame: boardState ? Blocks.frame(boardState) : []
    onRestart: boardState = Blocks.initial(app.level)
    soundFor: (previous,next) => next.lines>previous.lines ? "line" : next.board!==previous.board ? "lock" : ""
    onTick: updateGame(Blocks.move(boardState,"tick"))
    function action(name) {
        if (app.result || (name==="hold" && boardState.held)) return
        if (!playing) toggle()
        updateGame(Blocks.move(boardState,name))
        app.forceActiveFocus()
    }
    function key(code) {
        const index = [Qt.Key_Left,Qt.Key_Right,Qt.Key_Down,Qt.Key_Up,Qt.Key_Z,Qt.Key_C,Qt.Key_Space].indexOf(code)
        if (code===Qt.Key_P || code===Qt.Key_Return) toggle()
        else if (index>=0) action(["left","right","down","rotate","reverse","hold","drop"][index])
        else return false
        return true
    }
    playfield: Component {
        Grid {
            columns: 10; spacing: 2
            Repeater {
                model: 200
                BlockCell {
                    required property int index
                    width: Math.floor(Math.min(game.width/10,game.height/20))-2; height: width
                    app: game.app; value: game.frame[index] || 0
                }
            }
        }
    }
    actions: Component {
        Column {
            id: panel
            spacing: game.app.rowGap
            Repeater {
                model: [Eitr.I18n.tr("Hold"),Eitr.I18n.tr("Next")]
                Column {
                    id: group
                    required property int index
                    required property string modelData
                    spacing: game.app.rowGap
                    GameLabel { app: game.app; text: group.modelData; opacity: 0.8 }
                    Row {
                        spacing: 6
                        Repeater {
                            model: group.index ? 3 : 1
                            Rectangle {
                                id: box
                                required property int index
                                readonly property int kind: !game.boardState ? -1 : group.index ? game.boardState.queue[index] : game.boardState.hold
                                width: (panel.width-12)/3; height: 52; radius: game.app.radius; color: game.app.surface
                                Repeater {
                                    model: box.kind<0 ? [] : Blocks.cells(Blocks.piece(box.kind))
                                    BlockCell {
                                        required property var modelData
                                        app: game.app; value: box.kind+1; width: 12; height: 12
                                        x: (box.width-52)/2+(modelData[0]-3)*13+(box.kind>1 ? 6 : 0)
                                        y: (box.kind===0 ? 7 : 13)+modelData[1]*13
                                    }
                                }
                            }
                        }
                    }
                }
            }
            Grid {
                columns: 3; spacing: 6
                Repeater {
                    model: ["←","↻","→","↺","↓",""]
                    GameButton {
                        required property int index
                        required property string modelData
                        app: game.app; width: (panel.width-12)/3; height: game.app.compact ? 32 : 40; text: modelData; textSize: 18
                        shortcut: ["","↑","","Z","","C"][index]
                        available: !game.app.result && (index!==5 || !game.boardState?.held)
                        onClicked: game.action(["left","rotate","right","reverse","down","hold"][index])
                    }
                }
            }
            GameAction { leadingIcon: ""; app: game.app; width: panel.width; text: Eitr.I18n.tr("Drop"); shortcut: "Space"; available: !game.app.result; onClicked: game.action("drop") }
        }
    }
}
