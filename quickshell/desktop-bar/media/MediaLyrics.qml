import ".."
pragma ComponentBehavior: Bound
import QtQuick
import "../PanelStyle.js" as PanelStyle
import "Lyrics.js" as Lyrics

// Lyrics text (from the player or LRCLIB, see LyricsSource). Timed LRC lines
// ("[01:23.45] text") follow the song, the current one large and centred; scrolling
// pauses that for a few seconds and clicking a line seeks to it. Untimed lyrics
// scroll as plain text.
Item {
    id: lyrics
    required property string text
    required property real position
    required property color foreground
    required property color accent
    property bool canSeek: false
    readonly property var lines: Lyrics.parse(text)
    readonly property bool timed: lines.length > 0 && lines[0].time >= 0
    readonly property int current: Lyrics.current(lines, position)
    readonly property bool available: lines.length > 0
    property bool browsing: false
    signal seekRequested(real time)
    clip: true

    function follow(animated) {
        if (!timed || browsing || current < 0 || view.count === 0) return;
        const from = view.contentY;
        view.positionViewAtIndex(current, ListView.Center);
        const to = view.contentY;
        if (!animated || from === to) return;
        view.contentY = from;
        scroll.to = to;
        scroll.restart();
    }
    onCurrentChanged: follow(true)
    onLinesChanged: { browsing = false; Qt.callLater(follow, false); }
    onHeightChanged: Qt.callLater(follow, false)

    NumberAnimation {
        id: scroll
        target: view; property: "contentY"
        duration: DesktopStyle.motionDuration(400); easing.type: Easing.OutCubic
    }
    Timer {
        id: resume
        interval: 3000
        onTriggered: { lyrics.browsing = false; lyrics.follow(true); }
    }

    ListView {
        id: view
        anchors.fill: parent
        model: lyrics.lines
        spacing: 6
        boundsBehavior: Flickable.StopAtBounds
        // Room above the first and below the last line lets either sit in the centre.
        header: Item { width: 1; height: lyrics.timed ? view.height / 2 : 0 }
        footer: Item { width: 1; height: lyrics.timed ? view.height / 2 : 0 }
        onMovementStarted: { scroll.stop(); resume.stop(); lyrics.browsing = true; }
        onMovementEnded: if (lyrics.timed) resume.restart()
        // Each line reserves the height it needs as the current (larger, bold) line, so a
        // line that wraps only when current never changes height and shifts its neighbours.
        delegate: Item {
            id: line
            required property var modelData
            required property int index
            readonly property bool now: index === lyrics.current
            readonly property string words: modelData.text || "♪"
            width: view.width
            height: lyrics.timed ? Math.max(shown.implicitHeight, reserved.implicitHeight) : shown.implicitHeight
            Text {
                id: reserved
                visible: false
                width: parent.width
                wrapMode: Text.Wrap; textFormat: Text.PlainText
                text: line.words
                font.family: DesktopFonts.family; font.pixelSize: 16; font.weight: Font.Bold
            }
            Text {
                id: shown
                anchors.verticalCenter: parent.verticalCenter
                width: parent.width
                horizontalAlignment: Text.AlignHCenter; wrapMode: Text.Wrap; textFormat: Text.PlainText
                text: line.words
                color: line.now || pick.containsMouse ? lyrics.accent : lyrics.foreground
                opacity: !lyrics.timed || line.now || pick.containsMouse ? 1 : Math.max(0.25, 0.7 - Math.abs(line.index - lyrics.current) * 0.15)
                font.family: DesktopFonts.family; font.pixelSize: line.now ? 16 : PanelStyle.bodySize
                font.weight: line.now ? Font.Bold : Font.Normal
                Behavior on font.pixelSize { NumberAnimation { duration: DesktopStyle.motionDuration(200) } }
            }
            MouseArea {
                id: pick
                anchors.fill: parent
                enabled: lyrics.timed && lyrics.canSeek
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: {
                    resume.stop();
                    lyrics.browsing = false;
                    lyrics.seekRequested(line.modelData.time);
                }
            }
        }
    }
}
