import QtQuick

Rectangle {
    id: stone
    required property int piece
    property bool plain: false
    readonly property color ink: piece > 0 ? "#725530" : "#d2b980"
    radius: width / 2
    color: piece > 0 ? "#fff1cc" : "#202b27"
    border.color: ink
    border.width: Math.max(1, width * 0.035)
    Rectangle {
        visible: !stone.plain
        anchors.centerIn: parent
        width: parent.width * 0.74
        height: width
        radius: width / 2
        color: "transparent"
        border.color: stone.ink
        border.width: Math.max(1, width * 0.045)
    }
    Image {
        anchors.centerIn: parent
        width: parent.width * 0.53
        height: width
        visible: Math.abs(stone.piece) === 2
        source: "data:image/svg+xml," + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="80" height="80"><path fill="' +
            stone.ink + '" d="M5 23L2 8L11 15L16 4L21 15L30 8L27 23ZM5 25H27V28H5Z"/></svg>')
    }
}
