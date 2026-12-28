pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr
import "../desktop-bar/PanelStyle.js" as Style

Item {
    id: home
    required property var app
    property int cursor: 0
    function key(code) {
        if (code === Qt.Key_Left || code === Qt.Key_Right) cursor = (cursor+(code===Qt.Key_Left ? 11 : 1))%12
        else if (code === Qt.Key_Up || code === Qt.Key_Down) cursor = (cursor+(code===Qt.Key_Up ? 8 : 4))%12
        else if (app.activate(code)) app.show(cursor)
        else return false
        return true
    }
    Grid {
        anchors.fill: parent
        columns: 4
        spacing: Style.padding
        Repeater {
            model: home.app.ids.length
            Rectangle {
                id: tile
                required property int index
                width: (home.width - 3*Style.padding)/4
                height: (home.height - 2*Style.padding)/3
                readonly property bool active: home.cursor === index
                radius: home.app.radius
                color: active ? Qt.tint(home.app.surface,Qt.alpha(home.app.accent,0.09)) : home.app.surface
                border.width: active ? 2 : 1
                border.color: active ? home.app.accent : home.app.edge
                Item {
                    anchors.centerIn: parent
                    anchors.verticalCenterOffset: -25
                    width: 240
                    height: 152
                    scale: Math.min(1, tile.height/260, tile.width/300)
                    Loader {
                        anchors.centerIn: parent
                        sourceComponent: [chess,stones,mines,cards,preview][Math.min(4,tile.index)]
                        property int page: tile.index
                    }
                }
                GameLabel {
                    app: home.app
                    anchors.bottom: parent.bottom
                    anchors.left: parent.left
                    anchors.margins: 14
                    width: parent.width-52
                    minimumPixelSize: 11; fontSizeMode: Text.Fit
                    font.pixelSize: Style.headingSize
                    font.bold: true
                    text: home.app.names[tile.index]
                }
                GameLabel {
                    app: home.app
                    anchors.right: parent.right
                    anchors.bottom: parent.bottom
                    anchors.margins: 12
                    text: "→"
                    color: home.app.accent
                    font.pixelSize: Style.figureSize
                }
                GameLabel {
                    app: home.app
                    anchors.left: parent.left
                    anchors.bottom: parent.bottom
                    anchors.leftMargin: 14
                    anchors.bottomMargin: 38
                    font.pixelSize: Style.captionSize
                    color: home.app.accent
                    visible: !!home.app.saves[home.app.ids[tile.index]]?.progress
                    text: "● " + Eitr.I18n.tr("In progress")
                }
                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onPositionChanged: home.cursor = tile.index
                    onClicked: home.app.show(tile.index)
                }
            }
        }
    }
    Component { id: preview; GamePreview { app: home.app; page: parent.page } }
    Component {
        id: chess
        Item {
            width: 206; height: 150
            ChessPiece { x: 0; y: 29; code: "n"; width: 118; height: width }
            ChessPiece { x: 68; code: "K"; width: 148; height: width }
        }
    }
    Component {
        id: stones
        Item {
            width: 204; height: 144
            Stone { x: 87; y: 0; width: 112; height: width; piece: -1 }
            Stone { x: 6; y: 26; width: 116; height: width; piece: 2 }
        }
    }
    Component {
        id: mines
        Grid {
            columns: 4; spacing: 4; rotation: -6
            Repeater {
                model: 12
                Rectangle {
                    required property int index
                    width: 44; height: 44; radius: home.app.radius/2
                    color: Qt.alpha(home.app.accent, [1,4,5,8,9,10].includes(index) ? 0.08 : 0.32)
                    GameLabel {
                        app: home.app; anchors.centerIn: parent; font.pixelSize: 22
                        font.bold: true
                        color: parent.index===6 ? home.app.alert : home.app.accent
                        text: ["","1","","","1","2","⚑","","","1","1",""][parent.index]
                    }
                }
            }
        }
    }
    Component {
        id: cards
        Item {
            width: 202; height: 146
            Repeater {
                model: [37,25,0]
                PlayingCard {
                    required property int index
                    required property int modelData
                    app: home.app
                    x: 7+index*46; y: index===1 ? 0 : 12
                    rotation: (index-1)*14
                    width: 94; value: modelData
                }
            }
        }
    }
}
