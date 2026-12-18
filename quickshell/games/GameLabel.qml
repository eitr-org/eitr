import QtQuick
import "../desktop-bar/PanelStyle.js" as Style

Text {
    required property var app
    color: app.foreground
    font.family: app.family
    font.pixelSize: Style.bodySize
    font.features: Style.tabularFigures
    textFormat: Text.PlainText
    verticalAlignment: Text.AlignVCenter
}
