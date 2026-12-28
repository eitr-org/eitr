import QtQuick
import "../desktop-bar" as Desktop
import "../desktop-bar/PanelStyle.js" as Style

Desktop.PanelButton {
    id: control
    required property var app
    property string shortcut: ""
    trailingInset: cap.visible ? cap.width+16 : 8
    foreground: selected ? app.accent : app.foreground
    width: Math.max(36, metrics.advanceWidth + (leadingIcon ? 38 : 16) + trailingInset)
    height: 34
    radius: Style.controlRadius * app.scaleFactor
    Rectangle {
        id: cap
        visible: !!control.shortcut
        anchors.right: parent.right
        anchors.rightMargin: 8
        anchors.verticalCenter: parent.verticalCenter
        width: Math.max(22, key.implicitWidth + 10)
        height: 20
        radius: Math.min(height/3, Style.controlRadius * control.app.scaleFactor)
        color: Qt.alpha(control.app.foreground, Style.selectionAlpha(false,false))
        border.color: Qt.alpha(control.app.foreground, 0.3)
        GameLabel {
            id: key
            app: control.app
            anchors.centerIn: parent
            text: control.shortcut
            font.pixelSize: Style.captionSize
            font.bold: true
        }
    }
    TextMetrics {
        id: metrics
        text: control.text
        font.family: control.app.family
        font.pixelSize: control.textSize
    }
}
