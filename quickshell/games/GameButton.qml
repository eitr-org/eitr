import QtQuick
import "../desktop-bar" as Desktop
import "../desktop-bar/PanelStyle.js" as Style

Desktop.PanelButton {
    id: control
    required property var app
    foreground: selected ? app.accent : app.foreground
    width: Math.max(36, metrics.advanceWidth + 24)
    height: 34
    radius: Style.controlRadius * app.scaleFactor
    TextMetrics {
        id: metrics
        text: control.text
        font.family: control.app.family
        font.pixelSize: control.textSize
    }
}
