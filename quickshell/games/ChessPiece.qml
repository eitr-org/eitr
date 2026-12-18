import QtQuick

// Original 48-unit silhouettes with contrasting cuts and a shared stepped plinth.
Image {
    id: piece
    required property string code
    readonly property bool white: code === code.toUpperCase()
    readonly property string fill: white ? "#fdf9ee" : "#151c19"
    readonly property string ink: white ? "#17201c" : "#e4ebe2"
    readonly property string detail: white ? "#17201c" : "#b8c5b6"
    readonly property string strokeWidth: white ? "2.0" : "1.45"
    readonly property var shapes: ({
        p: {body: "M15 35Q20 29 19 23A8 8 0 1 1 29 23Q28 29 33 35Z", cuts: ""},
        r: {body: "M13 35L16 18L11 15V6H17V11H21V6H27V11H31V6H37V15L32 18L35 35Z", cuts: "M16 18H32M15 30H33"},
        n: {body: "M11 35Q14 31 22 26L25 19L15 25L9 22L16 12L21 10L20 4L27 8L32 6Q40 17 36 35Z", cuts: "M18 15L20 14M11 21L13 20M30 12Q35 20 32 28"},
        b: {body: "M12 35Q16 30 20 29C9 22 18 14 24 7C30 14 39 22 28 29Q32 30 36 35Z", cuts: "M28 13L22 21M19 28H29M24 4V7"},
        q: {body: "M14 35L7 13L18 23L24 9L30 23L41 13L34 35ZM5 10a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0 -5 0M21.5 6a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0 -5 0M38 10a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0 -5 0", cuts: "M14 30Q24 27 34 30"},
        k: {body: "M14 35L10 24Q5 10 19 15L24 19L29 15Q43 10 38 24L34 35ZM22 17V11H18V7H22V3H26V7H30V11H26V17Z", cuts: "M13 29Q24 25 35 29M24 19V26"}
    })
    readonly property var shape: shapes[code.toLowerCase()] || null
    sourceSize: Qt.size(180,180)
    source: !shape ? "" : "data:image/svg+xml," + encodeURIComponent(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="96" height="96">' +
        '<g fill="' + fill + '" stroke="' + ink + '" stroke-width="' + strokeWidth +
        '" stroke-linejoin="round" stroke-linecap="round"><path d="' + shape.body +
        '"/><path d="M12 35H36L39 42H9Z"/></g>' +
        (shape.cuts ? '<path fill="none" stroke="' + detail + '" stroke-width="1.35" stroke-linecap="round" d="' + shape.cuts + '"/>' : '') +
        '</svg>')
}
