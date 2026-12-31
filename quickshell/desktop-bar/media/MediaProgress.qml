import ".."
import QtQuick
import Eitr as Eitr
import "../PanelStyle.js" as PanelStyle

// The Media page's progress bar: drag or click to seek. While the song plays, the played
// part is a held note: two glowing strands twisting round each other, wider when the music
// is loud, with a few small sparks off the knob. Paused, live or with Reduce motion it is a plain bar.
Item {
    id: seek
    required property var player
    required property real position
    required property real length
    required property bool live
    required property bool playing
    required property color foreground
    required property color accent
    // Loudness of the current frame (0..1); the string shakes harder when the music is loud.
    property real energy: 0
    property bool active: true
    signal seekRequested(real time)
    height: 30
    readonly property bool pressed: drag.pressed
    property real dragValue: 0
    readonly property bool canSeek: !!player && player.canControl && player.canSeek && player.positionSupported && length > 0
    readonly property real fraction: length > 0 ? Math.max(0, Math.min(1, (pressed ? dragValue : position) / length)) : 0
    readonly property bool sustaining: active && playing && !live && !DesktopStyle.reduceMotion

    function timeLabel(seconds) {
        const value = Math.max(0, Math.floor(seconds || 0));
        return Math.floor(value / 60) + ":" + String(value % 60).padStart(2, "0");
    }

    Text {
        y: 6; visible: seek.live
        text: "● " + Eitr.I18n.tr("Live")
        color: seek.accent
        font.family: DesktopFonts.family; font.pixelSize: 11; font.bold: true
    }
    Rectangle {
        id: track
        visible: !seek.live
        y: 4; width: parent.width; height: 4; radius: 2
        color: Qt.alpha(seek.foreground, 0.15)
        Rectangle {
            visible: !seek.sustaining
            width: parent.width * seek.fraction; height: parent.height; radius: 2; color: seek.accent
        }
    }
    Canvas {
        id: note
        visible: seek.sustaining
        x: track.x - 6; y: track.y + track.height / 2 - height / 2
        width: track.width + 24; height: 28
        property real time: 0
        property var sparks: []
        FrameAnimation {
            running: note.visible
            onTriggered: {
                note.time += frameTime;
                note.step(frameTime);
                note.requestPaint();
            }
        }
        onVisibleChanged: if (!visible) sparks = []
        function step(seconds) {
            const knob = 6 + track.width * seek.fraction;
            const alive = sparks.filter(spark => (spark.life -= seconds) > 0);
            for (const spark of alive) {
                spark.x += spark.dx * seconds; spark.y += spark.dy * seconds;
                spark.dy += 40 * seconds;
            }
            // A few small sparks, a little livelier when the music is loud.
            if (alive.length < 12 && Math.random() < 0.25 + 0.5 * seek.energy) {
                const angle = -Math.PI / 2 + (Math.random() - 0.5) * 2;
                const speed = 12 + Math.random() * 20;
                alive.push({x: knob, y: height / 2, dx: Math.cos(angle) * speed - 10, dy: Math.sin(angle) * speed, life: 0.15 + Math.random() * 0.25});
            }
            sparks = alive;
        }
        onPaint: {
            const context = getContext("2d");
            context.reset();
            const start = 6, end = 6 + track.width * seek.fraction, middle = height / 2;
            if (end - start < 1) return;
            // Two thin strands twisting round each other, like a held note's tail: they cross
            // at regular points that travel along the string, and twist wider with the music.
            const twist = 2 + 1.5 * seek.energy;
            const strand = (position, side) => middle + side * Math.sin(position * 0.15 - time * 9) * twist;
            context.lineCap = "round"; context.lineJoin = "round";
            context.strokeStyle = Qt.alpha(seek.accent, 0.18);
            context.lineWidth = 7;
            context.beginPath();
            context.moveTo(start, middle); context.lineTo(end, middle);
            context.stroke();
            for (const side of [1, -1]) {
                for (const [width, alpha] of [[3.5, 0.3], [1.3, 1]]) {
                    context.strokeStyle = Qt.alpha(seek.accent, alpha);
                    context.lineWidth = width;
                    context.beginPath();
                    context.moveTo(start, strand(start, side));
                    for (let position = start + 1.5; position < end; position += 1.5) context.lineTo(position, strand(position, side));
                    context.lineTo(end, strand(end, side));
                    context.stroke();
                }
            }
            for (const spark of sparks) {
                context.fillStyle = Qt.alpha(seek.accent, Math.min(0.8, spark.life * 3));
                context.beginPath();
                context.arc(spark.x, spark.y, 0.7, 0, Math.PI * 2);
                context.fill();
            }
        }
    }
    Rectangle {
        visible: !seek.live
        x: track.width * seek.fraction - width / 2; y: track.y + track.height / 2 - height / 2
        width: drag.containsMouse || seek.pressed ? 12 : 8; height: width; radius: width / 2
        color: seek.accent
        Behavior on width { NumberAnimation { duration: DesktopStyle.motionDuration(120) } }
    }
    Text {
        y: 14; visible: !seek.live; text: seek.timeLabel(seek.pressed ? seek.dragValue : seek.position)
        color: seek.foreground; opacity: PanelStyle.secondaryTextOpacity
        font.family: DesktopFonts.family; font.pixelSize: 11; font.features: PanelStyle.tabularFigures
    }
    Text {
        y: 14; anchors.right: parent.right; visible: !seek.live
        text: seek.length > 0 ? seek.timeLabel(seek.length) : "--:--"
        color: seek.foreground; opacity: PanelStyle.secondaryTextOpacity
        font.family: DesktopFonts.family; font.pixelSize: 11; font.features: PanelStyle.tabularFigures
    }
    MouseArea {
        id: drag
        width: parent.width; height: 14
        enabled: seek.canSeek; hoverEnabled: true
        cursorShape: seek.canSeek ? Qt.PointingHandCursor : Qt.ArrowCursor
        preventStealing: true
        function valueAt(mouseX) { return Math.max(0, Math.min(1, mouseX / width)) * seek.length; }
        onPressed: function(mouse) { seek.dragValue = valueAt(mouse.x); }
        onPositionChanged: function(mouse) { if (pressed) seek.dragValue = valueAt(mouse.x); }
        onReleased: seek.seekRequested(seek.dragValue)
    }
}
