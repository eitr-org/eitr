import ".."
import QtQuick
import QtQuick.Controls.Basic
import "../PanelStyle.js" as PanelStyle

// A multi-line text box in the panels' style. It starts one line tall (or minimumHeight,
// to line up with a button beside it), grows with the text up to maximumLines and then
// scrolls. Enter emits submitted(); Shift+Enter adds a new line.
ScrollView {
    id: box
    required property color foreground
    property color accent: foreground
    property alias text: area.text
    property alias placeholderText: area.placeholderText
    property alias readOnly: area.readOnly
    property int maximumLines: 5
    property real minimumHeight: 0
    readonly property real lineHeight: Math.ceil(fontMetrics.height)
    readonly property real oneLineHeight: Math.max(minimumHeight, lineHeight + 16)
    signal submitted()

    function forceActiveFocus() { area.forceActiveFocus(); }
    function clear() { area.clear(); }

    implicitWidth: 200
    implicitHeight: Math.min(lineHeight * maximumLines + area.topPadding + area.bottomPadding,
                             Math.max(oneLineHeight, area.implicitHeight))
    Accessible.name: area.placeholderText

    FontMetrics { id: fontMetrics; font: area.font }

    TextArea {
        id: area
        topPadding: Math.max(0, Math.floor((box.oneLineHeight - box.lineHeight) / 2))
        bottomPadding: topPadding
        leftPadding: 10; rightPadding: 10
        color: box.foreground
        placeholderTextColor: Qt.alpha(box.foreground, PanelStyle.secondaryTextOpacity)
        selectionColor: box.accent
        selectedTextColor: box.foreground
        wrapMode: TextEdit.Wrap
        selectByMouse: true
        font.family: DesktopFonts.family
        font.pixelSize: PanelStyle.bodySize
        background: Rectangle {
            radius: DesktopStyle.radius(PanelStyle.controlRadius)
            color: Qt.alpha(box.foreground, 0.08)
            border.width: 1
            border.color: area.activeFocus ? box.accent : "transparent"
        }
        Keys.onPressed: function(event) {
            if ((event.key === Qt.Key_Return || event.key === Qt.Key_Enter) && !(event.modifiers & Qt.ShiftModifier)) {
                event.accepted = true;
                box.submitted();
            }
        }
    }
}
