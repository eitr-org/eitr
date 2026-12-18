pragma ComponentBehavior: Bound
import QtQuick

Rectangle {
    id: tile
    required property var app
    required property int face
    property bool marked: false
    property bool raised: false
    readonly property int suit: Math.floor(face/9)
    readonly property int rank: face%9+1
    readonly property color ink: [app.accent,app.foreground,app.alert,app.accent][Math.max(0,suit)]
    radius: Math.min(app.radius,width*0.1)
    color: Qt.tint(app.background,Qt.alpha(app.foreground,0.36))
    Rectangle {
        width: parent.width-3; height: parent.height-5; radius: parent.radius
        color: Qt.tint(tile.app.background,Qt.alpha(tile.app.foreground,tile.raised ? 0.18 : 0.09))
        border.width: tile.marked ? 3 : 1
        border.color: tile.marked ? tile.app.accent : Qt.alpha(tile.app.foreground,0.38)
        GameLabel {
            app: tile.app; x: 5; y: 2; color: tile.ink
            font.bold: true; font.pixelSize: tile.width*0.23
            text: tile.suit===3 ? "" : tile.rank
        }
        GameLabel {
            anchors.centerIn: parent; app: tile.app
            font.pixelSize: tile.width*0.55; font.bold: true; color: tile.rank%2 ? tile.app.alert : tile.app.accent
            text: tile.suit===3 ? ["東","南","西","北","中","發","白","✿","❄"][tile.rank-1] : ""
        }
        Item {
            anchors.centerIn: parent; anchors.verticalCenterOffset: tile.height*0.065
            width: tile.width*0.65; height: tile.height*0.58
            Repeater {
                model: tile.suit===3 ? 0 : tile.rank
                Rectangle {
                    required property int index
                    readonly property int cols: tile.rank<=3 ? 1 : tile.rank<=6 ? 2 : 3
                    readonly property int rows: Math.ceil(tile.rank/cols)
                    width: tile.width*(tile.suit===1 ? 0.095 : tile.rank===1 ? 0.4 : 0.17)
                    height: tile.suit===1 ? tile.width*0.21 : width
                    x: (index%cols+0.5)*parent.width/cols-width/2
                    y: (Math.floor(index/cols)+0.5)*parent.height/rows-height/2
                    rotation: tile.suit===2 ? 45 : 0
                    radius: tile.suit===0 ? width/2 : 1
                    color: tile.suit===0 ? "transparent" : tile.ink
                    border.width: tile.suit===0 ? Math.max(2,width/4) : 0; border.color: tile.ink
                }
            }
        }
    }
}
