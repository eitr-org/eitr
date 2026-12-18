pragma ComponentBehavior: Bound
import QtQuick

Item {
    id: art
    required property var app
    required property int page
    width: 210; height: 148
    Loader {
        anchors.centerIn: parent
        sourceComponent: [numbers,discs,discs,tiles,arcade,arcade,points,discs][art.page-4]
    }
    Component {
        id: numbers
        Grid {
            columns: 3; spacing: 3; rotation: -5
            Repeater {
                model: [7,1,0,0,3,9,4,0,6]
                Rectangle {
                    required property int modelData
                    width: 47; height: width; radius: 4; color: modelData ? art.app.back : art.app.edge
                    GameLabel {
                        app: art.app; anchors.centerIn: parent; text: parent.modelData || ""
                        font.pixelSize: 26; font.bold: true
                    }
                }
            }
        }
    }
    Component {
        id: discs
        Grid {
            columns: art.page===6 ? 4 : 3; spacing: art.page===11 ? 0 : 3; rotation: art.page===6 ? -5 : 5
            Repeater {
                model: art.page===6 ? [0,0,-1,0,-1,1,1,0,1,1,-1,1] : art.page===11 ?
                    [0,1,0,1,-1,-1,0,-1,0] : [0,-1,1,1,1,-1,0,-1,1]
                Rectangle {
                    required property int modelData
                    width: 47; height: width; radius: art.page===6 ? 24 : 2
                    color: art.app.back
                    GoPoint { visible: art.page===11; app: art.app; anchors.fill: parent; pos: 40; size: 9 }
                    Stone { anchors.centerIn: parent; visible: piece!==0; piece: parent.modelData; plain: true; width: 41; height: width }
                }
            }
        }
    }
    Component {
        id: tiles
        Item {
            width: 206; height: 146
            Repeater {
                model: [4,27,2]
                MahjongTile {
                    required property int modelData
                    required property int index
                    app: art.app; face: modelData; raised: true
                    width: 87; height: 116; x: index*58; y: index===1 ? 0 : 22
                    rotation: (index-1)*12
                }
            }
        }
    }
    Component {
        id: arcade
        Grid {
            columns: 7; spacing: 3; rotation: -5
            Repeater {
                model: art.page===8 ? [0,0,0,0,0,0,0,0,1,1,1,0,0,0,0,1,0,1,0,0,2,0,1,0,1,1,1,0,0,0,0,0,0,0,0] :
                    [0,0,0,3,0,0,0,0,0,3,3,3,0,0,0,0,0,0,0,0,1,2,2,0,0,0,0,1,2,2,4,4,4,4,1]
                BlockCell {
                    required property int modelData
                    app: art.app; width: 26; height: width; value: modelData
                    radius: art.page===8 ? 12 : 4
                }
            }
        }
    }
    Component {
        id: points
        Row {
            spacing: 6
            Repeater {
                model: [-2,3,-1,2]
                Column {
                    id: pile
                    required property int modelData
                    spacing: 1
                    Repeater {
                        model: Math.abs(pile.modelData)
                        Stone { width: 46; height: width; plain: true; piece: Math.sign(pile.modelData) }
                    }
                }
            }
        }
    }
}
