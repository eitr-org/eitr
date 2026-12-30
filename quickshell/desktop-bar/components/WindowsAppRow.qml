import ".."
import QtQuick
import Eitr as Eitr
import "../PanelStyle.js" as PanelStyle

// One discovered Windows app in Settings > Windows VM > Apps, using WiFi row metrics
// and the shared PanelSwitch for toggling its launcher entry.
Rectangle {
    id: row
    required property var modelData
    required property color foreground
    required property color accent
    property bool busy: false
    readonly property bool shown: !!modelData.enabled
    signal toggled(bool checked)

    height: Math.max(PanelStyle.selectionRowHeight, labels.implicitHeight + 14)
    radius: DesktopStyle.radius(PanelStyle.controlRadius)
    color: Qt.alpha(row.foreground, PanelStyle.selectionAlpha(row.shown, rowHover.hovered))
    border.width: PanelStyle.selectionBorderWidth(row.shown)
    border.color: Qt.alpha(row.foreground, PanelStyle.selectionBorderAlpha)

    HoverHandler { id: rowHover }

    Item {
        x: PanelStyle.selectionInset
        width: PanelStyle.selectionIconSize
        height: PanelStyle.selectionIconSize
        anchors.verticalCenter: parent.verticalCenter

        Image {
            id: appIcon
            anchors.fill: parent
            visible: status === Image.Ready
            source: row.modelData.icon ? ("file://" + row.modelData.icon) : ""
            sourceSize: Qt.size(PanelStyle.selectionIconSize, PanelStyle.selectionIconSize)
            fillMode: Image.PreserveAspectFit
            smooth: true
            asynchronous: true
        }
        Text {
            anchors.centerIn: parent
            visible: !appIcon.visible
            text: "\u{F05B3}"
            color: row.foreground
            font.family: DesktopFonts.family
            font.pixelSize: PanelStyle.selectionIconSize
        }
    }

    Column {
        id: labels
        x: PanelStyle.selectionTextInset
        width: Math.max(0, parent.width - PanelStyle.selectionTextInset - launcherSwitch.width - PanelStyle.selectionActionInset - 16)
        anchors.verticalCenter: parent.verticalCenter
        spacing: PanelStyle.selectionDetailGap

        Text {
            width: parent.width
            elide: Text.ElideRight
            textFormat: Text.PlainText
            text: row.modelData.name || ""
            color: row.foreground
            font.family: DesktopFonts.family
            font.pixelSize: PanelStyle.bodySize
        }
        Text {
            width: parent.width
            visible: !!(row.modelData.description && row.modelData.description.length > 0)
            elide: Text.ElideRight
            textFormat: Text.PlainText
            text: row.modelData.description || ""
            color: row.foreground
            opacity: PanelStyle.secondaryTextOpacity
            font.family: DesktopFonts.family
            font.pixelSize: PanelStyle.captionSize
        }
    }

    PanelSwitch {
        id: launcherSwitch
        objectName: "windows-app-switch-" + (row.modelData.id || "")
        anchors.right: parent.right
        anchors.rightMargin: PanelStyle.selectionActionInset + 4
        anchors.verticalCenter: parent.verticalCenter
        foreground: row.foreground
        accent: row.accent
        checked: row.shown
        enabled: !row.busy
        Accessible.name: Eitr.I18n.tr("Show %1 in launcher").arg(row.modelData.name || "")
        onToggled: row.toggled(checked)
    }
}
