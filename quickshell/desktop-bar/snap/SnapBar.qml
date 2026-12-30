import ".."
import QtQuick
import "../PanelStyle.js" as PanelStyle

Rectangle {
    id: strip
    required property color background
    required property color foreground
    required property color accent
    required property var icons
    required property int layout
    required property int zone
    color: background
    radius: DesktopStyle.radius(PanelStyle.cornerRadius)
    border.color: Qt.alpha(foreground, PanelStyle.selectionBorderAlpha)
    Repeater {
        model: strip.icons
        Rectangle {
            required property var modelData
            readonly property bool current: modelData[4] === strip.layout && modelData[5] === strip.zone
            x: modelData[0] + 1; y: modelData[1] + 1
            width: modelData[2] - 2; height: modelData[3] - 2
            radius: DesktopStyle.radius(PanelStyle.controlRadius)
            color: current ? strip.accent : Qt.alpha(strip.foreground, modelData[4] === strip.layout ? 0.22 : 0.1)
            border.color: Qt.alpha(strip.foreground, PanelStyle.selectionBorderAlpha)
            border.width: PanelStyle.selectionBorderWidth(current)
        }
    }
}
