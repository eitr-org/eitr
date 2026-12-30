import ".."
import QtQuick
import "../DockModel.js" as DockModel
import Quickshell
import Quickshell.Wayland
import Eitr as Eitr
import "../PanelStyle.js" as PanelStyle
import "../WorkspaceModel.js" as WorkspaceModel

Rectangle {
    id: picker
    required property color foreground
    required property color background
    required property color accent
    required property var windows
    signal picked(var window)
    signal dismissed()
    color: background
    border.color: Qt.alpha(foreground, PanelStyle.selectionBorderAlpha)
    radius: DesktopStyle.radius(PanelStyle.cornerRadius)
    opacity: visible ? 1 : 0
    Behavior on opacity { enabled: picker.visible; NumberAnimation { duration: DesktopStyle.motionDuration(320) } }
    focus: true
    Keys.onPressed: event => {
        if (event.key === Qt.Key_Escape) dismissed();
        else if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) {
            if (grid.currentIndex >= 0) picked(windows[grid.currentIndex]);
        } else {
            const direction = event.key === Qt.Key_Left ? "left" : event.key === Qt.Key_Right ? "right"
                : event.key === Qt.Key_Up ? "up" : event.key === Qt.Key_Down ? "down" : "";
            if (!direction) return;
            grid.currentIndex = WorkspaceModel.selection(grid.currentIndex, direction, grid.columns, windows.length);
        }
        event.accepted = true;
    }
    MouseArea { anchors.fill: parent; onClicked: picker.dismissed() }
    GridView {
        id: grid
        anchors.fill: parent
        anchors.margins: Math.min(PanelStyle.padding, picker.height / 10, picker.width / 10)
        clip: true
        model: picker.windows
        keyNavigationEnabled: false
        boundsBehavior: Flickable.StopAtBounds
        readonly property int columns: Math.max(1, Math.min(count, Math.floor(width / 190)))
        readonly property int rows: Math.max(1, Math.ceil(count / columns))
        cellWidth: Math.max(1, Math.floor(width / columns))
        cellHeight: Math.max(1, Math.min(220, Math.floor(height / Math.min(rows, Math.max(1, Math.floor(height / 136))))))
        delegate: Item {
            id: cell
            required property var modelData
            required property int index
            width: grid.cellWidth; height: grid.cellHeight
            readonly property bool selected: GridView.isCurrentItem
            readonly property string app: DockModel.applicationClass((modelData.lastIpcObject || {}).class || "")
            Rectangle {
                anchors.fill: parent
                anchors.margins: PanelStyle.selectionRowGap / 2
                color: Qt.alpha(picker.foreground, PanelStyle.selectionAlpha(cell.selected, hover.hovered))
                border.color: cell.selected ? picker.accent : Qt.alpha(picker.foreground, PanelStyle.selectionBorderAlpha)
                border.width: cell.selected ? 2 : 1
                radius: DesktopStyle.radius(PanelStyle.controlRadius)
                Item {
                    anchors { top: parent.top; bottom: label.top; left: parent.left; right: parent.right; margins: 10 }
                    ScreencopyView {
                        id: thumbnail
                        anchors.centerIn: parent
                        width: Math.min(parent.width, implicitWidth)
                        height: Math.min(parent.height, implicitHeight)
                        constraintSize: Qt.size(Math.max(1, parent.width), Math.max(1, parent.height))
                        captureSource: picker.visible ? cell.modelData.wayland || null : null
                        live: false
                        onCaptureSourceChanged: if (captureSource) Qt.callLater(function() {
                            if (thumbnail.captureSource) thumbnail.captureFrame();
                        })
                    }
                    Image {
                        id: icon
                        anchors.centerIn: parent
                        visible: !thumbnail.hasContent
                        readonly property var entry: visible && cell.app ? DesktopEntries.heuristicLookup(cell.app) : null
                        source: entry && entry.icon ? Quickshell.iconPath(entry.icon, true) : ""
                        sourceSize: Qt.size(40, 40)
                    }
                    Text {
                        anchors.centerIn: parent
                        visible: !thumbnail.hasContent && icon.status !== Image.Ready
                        text: "󰖲"
                        color: picker.foreground
                        font.family: DesktopFonts.family; font.pixelSize: 32
                    }
                }
                Text {
                    id: label
                    anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 10 }
                    horizontalAlignment: Text.AlignHCenter
                    text: cell.modelData.title || cell.app || Eitr.I18n.tr("Window")
                    textFormat: Text.PlainText
                    elide: Text.ElideRight
                    color: picker.foreground
                    font.family: DesktopFonts.family; font.pixelSize: PanelStyle.bodySize
                }
                HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                TapHandler { onTapped: picker.picked(cell.modelData) }
            }
        }
    }
}
