import QtQuick
import "Go.js" as Go

Item {
    id: point
    required property var app
    required property int pos
    required property int size
    property int owner: 0
    readonly property color ink: Qt.alpha(app.foreground,0.55)
    Rectangle {
        x: point.pos%point.size===0 ? parent.width/2 : 0
        y: parent.height/2
        width: point.pos%point.size===point.size-1 ? parent.width/2 : parent.width-x
        height: 1; color: point.ink
    }
    Rectangle {
        x: parent.width/2
        y: point.pos<point.size ? parent.height/2 : 0
        height: point.pos>=point.size*(point.size-1) ? parent.height/2 : parent.height-y
        width: 1; color: point.ink
    }
    Rectangle {
        visible: !!point.owner || Go.stars(point.size).includes(point.pos)
        width: point.owner ? point.width*0.31 : 6; height: width
        anchors.centerIn: parent; radius: point.owner ? 0 : 3
        color: point.owner ? (point.owner>0 ? "#fff1cc" : "#202b27") : point.app.foreground
        border.color: point.owner ? (point.owner>0 ? "#725530" : "#d2b980") : point.app.foreground
    }
}
