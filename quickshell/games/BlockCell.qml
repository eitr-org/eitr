import QtQuick

Rectangle {
    id: cell
    required property var app
    required property int value
    readonly property color ink: Math.abs(value)%3===1 ? app.accent : Math.abs(value)%3===2 ? app.alert : app.foreground
    color: value>0 ? ink : value<0 ? Qt.alpha(ink,0.13) : app.surface
    border.width: value<0 ? 1 : 0; border.color: ink
    radius: Math.min(width*0.24,app.radius)
    Rectangle {
        visible: cell.value>0
        anchors.centerIn: parent
        width: parent.width*0.42; height: width
        radius: cell.value%2 ? width/2 : width*0.15
        rotation: cell.value>4 ? 45 : 0
        color: Qt.alpha(cell.app.background,0.3)
    }
}
