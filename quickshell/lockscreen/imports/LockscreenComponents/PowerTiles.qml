import QtQuick
import Eitr as Eitr

// Restart, Shut Down and Sleep as rounded tiles (an icon in a circle, a title and a
// caption), for designs without power controls of their own. They work on the lock
// screen and on the SDDM login screen alike. On the lock a first click only arms a
// tile ("Click again"), so a stray click never ends the session. Compact tiles show
// only the icon circle, for designs with little room; an armed one turns red.
Row {
    id: tiles
    objectName: "powerTiles"

    required property var auth
    required property bool locked
    property real unit: 1
    property color tile: "#25232a"
    property color tileHover: "#322a3e"
    property color circle: "#3a3247"
    property color title: "#e6e1e5"
    property color caption: "#958da5"
    property color alert: "#ffb4ab"
    property string fontFamily: "JetBrainsMono Nerd Font"
    property bool showSleep: true
    property bool compact: false
    property string armed: ""

    spacing: 12 * unit
    readonly property real tileWidth: compact ? 44 * unit : (width - spacing * (actions.length - 1)) / actions.length
    readonly property var actions: [
        {id: "reboot", icon: "\u{F0709}", title: Eitr.I18n.tr("Restart"), caption: Eitr.I18n.tr("Reboot")},
        {id: "powerOff", icon: "\u{F0425}", title: Eitr.I18n.tr("Shut Down"), caption: Eitr.I18n.tr("Power off")}
    ].concat(showSleep ? [{id: "suspend", icon: "\u{F04B2}", title: Eitr.I18n.tr("Sleep"), caption: Eitr.I18n.tr("Suspend")}] : [])

    function activate(action) {
        if (locked && armed !== action) {
            armed = action;
            disarm.restart();
            return;
        }
        armed = "";
        if (auth && typeof auth[action] === "function") auth[action]();
    }
    Timer { id: disarm; interval: 4000; onTriggered: tiles.armed = "" }

    Repeater {
        model: tiles.actions
        Rectangle {
            id: tileItem
            required property var modelData
            readonly property bool isArmed: tiles.armed === modelData.id
            objectName: "powerTile-" + modelData.id
            width: tiles.tileWidth; height: (tiles.compact ? 44 : 64) * tiles.unit; radius: height / 2
            color: isArmed ? Qt.alpha(tiles.alert, 0.18) : mouse.containsMouse ? tiles.tileHover : tiles.tile
            border.width: isArmed ? 1.5 * tiles.unit : 0
            border.color: tiles.alert
            scale: mouse.pressed ? 0.95 : mouse.containsMouse ? 1.03 : 1
            Behavior on color { ColorAnimation { duration: 150 } }
            Behavior on scale { NumberAnimation { duration: 200; easing.type: Easing.OutBack } }
            Row {
                anchors.fill: parent
                anchors.leftMargin: (tiles.compact ? 0 : 10) * tiles.unit; anchors.rightMargin: (tiles.compact ? 0 : 12) * tiles.unit
                spacing: 10 * tiles.unit
                Rectangle {
                    width: 44 * tiles.unit; height: width; radius: width / 2
                    anchors.verticalCenter: parent.verticalCenter
                    color: tileItem.isArmed ? Qt.alpha(tiles.alert, 0.3) : tiles.circle
                    Text {
                        anchors.centerIn: parent
                        text: tileItem.modelData.icon
                        color: tileItem.isArmed ? tiles.alert : tiles.title
                        font.family: tiles.fontFamily; font.pixelSize: 20 * tiles.unit
                    }
                }
                Column {
                    visible: !tiles.compact
                    anchors.verticalCenter: parent.verticalCenter
                    width: parent.width - 54 * tiles.unit
                    spacing: 2 * tiles.unit
                    Text {
                        width: parent.width; elide: Text.ElideRight
                        text: tileItem.modelData.title
                        color: tiles.title
                        font.family: tiles.fontFamily; font.pixelSize: 13 * tiles.unit; font.bold: true
                    }
                    Text {
                        width: parent.width; elide: Text.ElideRight
                        text: tileItem.isArmed ? Eitr.I18n.tr("Click again") : tileItem.modelData.caption
                        color: tileItem.isArmed ? tiles.alert : tiles.caption
                        font.family: tiles.fontFamily; font.pixelSize: 10 * tiles.unit
                    }
                }
            }
            MouseArea {
                id: mouse
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: tiles.activate(tileItem.modelData.id)
            }
        }
    }
}
