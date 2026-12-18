pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr
import "Blocks.js" as Blocks

Arcade {
    id: game
    readonly property var frame: boardState ? Blocks.frame(boardState) : []
    onRestart: boardState = Blocks.initial(app.level)
    onTick: updateGame(Blocks.move(boardState,"tick"))
    function action(name) {
        if (app.result) return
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
                    width: Math.floor(Math.min((game.width-250)/10,game.height/20))-2; height: width
                    app: game.app; value: game.frame[index] || 0
                }
            }
        }
    }
    details: Component {
        Column {
            id: panel
            spacing: 11
            GameLabel { app: game.app; text: Eitr.I18n.tr("Lines")+"  "+(game.boardState ? game.boardState.lines : 0) }
            Repeater {
                model: [Eitr.I18n.tr("Hold"),Eitr.I18n.tr("Next")]
                Column {
                    id: group
                    required property int index
                    required property string modelData
                    spacing: 7
                    GameLabel { app: game.app; text: group.modelData; opacity: 0.8 }
                    Row {
                        spacing: 6
                        Repeater {
                            model: group.index ? 3 : 1
                            Rectangle {
                                id: box
                                required property int index
                                readonly property int kind: !game.boardState ? -1 : group.index ? game.boardState.queue[index] : game.boardState.hold
                                width: 65; height: 52; radius: game.app.radius; color: game.app.surface
                                Repeater {
                                    model: box.kind<0 ? [] : Blocks.cells(Blocks.piece(box.kind))
                                    BlockCell {
                                        required property var modelData
                                        app: game.app; value: box.kind+1; width: 12; height: 12
                                        x: 6+(modelData[0]-3)*13+(box.kind>1 ? 6 : 0)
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
                    model: ["←","↑ ↻","→","Z ↺","↓","C"]
                    GameButton {
                        required property int index
                        required property string modelData
                        app: game.app; width: 65; height: 39; text: modelData; textSize: 16
                        onClicked: game.action(["left","rotate","right","reverse","down","hold"][index])
                    }
                }
            }
            GameButton { app: game.app; width: panel.width; text: Eitr.I18n.tr("Drop")+"  ␣"; onClicked: game.action("drop") }
        }
    }
}
