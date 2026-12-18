pragma ComponentBehavior: Bound
import QtQuick
import "Solitaire.js" as Game

Rectangle {
    id: card
    required property var app
    required property int value
    property bool faceDown: false
    property bool selected: false
    readonly property int suit: Game.suit(value)
    readonly property color ink: suit % 2 ? "#b23842" : "#172b26"
    readonly property string rank: ["A","2","3","4","5","6","7","8","9","10","J","Q","K"][Game.rank(value)] || ""
    readonly property var marks: [
        "M20 2C15 10 2 15 3 24Q6 35 18 28L14 38H26L22 28Q34 35 37 24C38 15 25 10 20 2",
        "M20 37C16 33 2 22 2 13C2 1 16 0 20 10C24 0 38 1 38 13C38 22 24 33 20 37",
        "M17 29C0 41 -5 15 12 17C3 -2 37 -2 28 17C45 15 40 41 23 29L26 38H14Z",
        "M20 1L36 20L20 39L4 20Z"]
    height: width * 1.36
    radius: width * 0.065
    color: faceDown ? app.back : "#fffcf4"
    border.width: selected ? 4 : 1
    border.color: selected ? "#e5a039" : faceDown ? app.accent : "#a8b1a8"
    component SuitMark: Image {
        height: width
        sourceSize: Qt.size(90,90)
        source: "data:image/svg+xml," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><path fill="' +
            card.ink + '" d="' + card.marks[card.suit] + '"/></svg>')
    }
    Repeater {
        model: card.faceDown ? 0 : 2
        Item {
            required property int index
            anchors.fill: parent
            rotation: index * 180
            Text {
                x: card.width * 0.07
                y: card.width * 0.018
                font.family: card.app.family
                font.bold: true
                font.pixelSize: card.width * 0.18
                text: card.rank
                color: card.ink
                SuitMark { anchors.left: parent.right; anchors.leftMargin: 3; anchors.verticalCenter: parent.verticalCenter; width: card.width * 0.145 }
            }
        }
    }
    SuitMark { visible: !card.faceDown; anchors.centerIn: parent; width: card.width * 0.48 }
    Rectangle {
        visible: card.faceDown
        anchors.fill: parent
        anchors.margins: card.width * 0.055
        radius: card.radius / 2
        color: "transparent"
        border.color: Qt.alpha(card.app.accent,0.6)
        Repeater {
            model: card.faceDown ? 4 : 0
            Rectangle {
                required property int index
                anchors.centerIn: parent
                width: card.width * (0.54 - 0.13 * index)
                height: width
                rotation: 45
                color: index === 3 ? card.app.accent : "transparent"
                border.color: card.app.accent
            }
        }
    }
}
