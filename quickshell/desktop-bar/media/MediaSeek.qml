import ".."
import QtQuick
import "../MediaModel.js" as MediaModel

// The player position is sampled only while the surface is active. A drag previews
// its target without moving playback until release.
MouseArea {
    id: seek
    required property var player
    required property bool active
    property int pollInterval: 250
    property real duration: MediaModel.duration(player)
    readonly property bool canSeek: !!player && player.canControl && player.canSeek && player.positionSupported && duration > 0
    property real position: 0
    readonly property real preview: pressed ? valueAt(mouseX) : position
    readonly property real fraction: duration > 0 ? Math.max(0, Math.min(1, preview / duration)) : 0

    enabled: canSeek
    hoverEnabled: true
    preventStealing: true
    cursorShape: canSeek ? Qt.PointingHandCursor : Qt.ArrowCursor
    function valueAt(pixel) {
        return width > 0 ? Math.max(0, Math.min(1, pixel / width)) * duration : 0;
    }
    function seekTo(seconds) {
        if (!canSeek) return;
        player.position = seconds;
        position = seconds;
    }
    onReleased: function(mouse) { seekTo(valueAt(mouse.x)); }
    Timer {
        interval: seek.pollInterval
        repeat: true
        triggeredOnStart: true
        running: seek.active && !!seek.player && !MediaModel.isLive(seek.player)
        onTriggered: if (!seek.pressed) seek.position = seek.player.position
    }
}
