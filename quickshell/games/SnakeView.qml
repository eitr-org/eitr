pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr
import "Snake.js" as Snake

Arcade {
    id: game
    extraMetrics: boardState ? [Eitr.I18n.tr("Length"), boardState.body.length] : []
    onRestart: boardState = Snake.initial(app.level)
    soundFor: (previous,next) => next.score>previous.score ? "eat" : ""
    onTick: updateGame(Snake.tick(boardState))
    function key(code) {
        if (app.result) return false
        const index = [Qt.Key_Left,Qt.Key_Right,Qt.Key_Up,Qt.Key_Down].indexOf(code)
        if (code===Qt.Key_P || app.activate(code)) toggle()
        else if (index>=0) {
            if (!playing) toggle()
            boardState = Snake.turn(boardState,[-1,1,-boardState.width,boardState.width][index])
        } else return false
        return true
    }
    playfield: Component {
        Rectangle {
            id: field
            readonly property int unit: Math.floor(Math.min(game.width/24,game.height/20))
            width: unit*24; height: unit*20
            color: game.app.surface; radius: game.app.radius
            border.color: game.boardState && game.boardState.wrap ? game.app.edge : game.app.accent
            border.width: 2
            Repeater {
                model: 24*20
                Rectangle {
                    required property int index
                    x: (index%24+0.5)*field.unit; y: (Math.floor(index/24)+0.5)*field.unit
                    width: 2; height: 2; color: game.app.edge
                }
            }
            Repeater {
                model: game.boardState ? game.boardState.walls : []
                Rectangle {
                    required property int modelData
                    width: field.unit-2; height: width; radius: 3; color: game.app.foreground
                    x: modelData%24*field.unit+1; y: Math.floor(modelData/24)*field.unit+1
                }
            }
            Repeater {
                model: game.boardState ? game.boardState.body.length : 0
                Rectangle {
                    required property int index
                    readonly property int pos: game.boardState.body[index] || 0
                    x: pos%24*field.unit+1; y: Math.floor(pos/24)*field.unit+1
                    width: field.unit-2; height: width; radius: width*(index ? 0.26 : 0.43)
                    color: game.app.accent; opacity: 1-0.55*index/game.boardState.body.length
                    Rectangle {
                        visible: !parent.index
                        width: field.unit*0.24; height: width; radius: width/2
                        anchors.centerIn: parent; color: game.app.background
                        anchors.horizontalCenterOffset: Math.abs(game.boardState.direction)===1 ? game.boardState.direction*width : 0
                        anchors.verticalCenterOffset: Math.trunc(game.boardState.direction/24)*width
                    }
                }
            }
            Rectangle {
                readonly property int pos: game.boardState ? game.boardState.food : -1
                visible: pos>=0
                x: (pos%24+0.15)*field.unit; y: (Math.floor(pos/24)+0.15)*field.unit
                width: field.unit*0.7; height: width; radius: width/2; color: game.app.alert
            }
        }
    }
    actions: Component {
        Grid {
            columns: 3; spacing: 6
            Repeater {
                model: ["","↑","","←","↓","→"]
                GameButton {
                    required property int index
                    required property string modelData
                    app: game.app; width: (parent.width-12)/3; height: game.app.compact ? 32 : 40; text: modelData; textSize: 18
                    available: !!modelData && !game.app.result
                    color: modelData ? fillColor : "transparent"
                    onClicked: game.key([0,Qt.Key_Up,0,Qt.Key_Left,Qt.Key_Down,Qt.Key_Right][index])
                }
            }
        }
    }
}
