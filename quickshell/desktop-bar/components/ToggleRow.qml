import ".."
import QtQuick
import Eitr as Eitr
ControlRow {
    id: row
    required property color accent
    property bool checked: false
    property bool available: true
    // An optional edit button before the switch, for settings that open their own options.
    property bool editable: false
    property color tooltipBackground: "#20242c"
    signal toggled(bool checked)
    signal editRequested()
    property real controlInset: 0
    // PanelSwitch draws its track and knob in 42 px; a narrower slot cut its right edge.
    controlWidth: 42 + (editable ? 30 : 0) + controlInset
    Row {
        anchors.right: parent.right
        spacing: 6
        PanelButton {
            id: editButton
            visible: row.editable
            anchors.verticalCenter: parent.verticalCenter
            width: 24; height: 24; icon: true; iconSize: 14
            foreground: row.foreground
            text: "\uf040"
            Accessible.name: Eitr.I18n.tr("Edit %1").arg(row.text)
            onClicked: row.editRequested()
            HoverHandler { id: editHover }
            BarTooltip { target: editButton; hovered: editHover.hovered; text: Eitr.I18n.tr("Edit"); foreground: row.foreground; background: row.tooltipBackground }
        }
        PanelSwitch {
            width: 42
            foreground: row.foreground; accent: row.accent
            checked: row.checked; enabled: row.available
            Accessible.name: row.text
            onToggled: row.toggled(checked)
        }
    }
}
