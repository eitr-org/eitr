import ".."
import QtQuick

Item {
    id: picture
    property color background: "#20242c"
    property color foreground: "#eeeeee"
    property color gold: foreground
    property string value: "bars"
    property real phase: 0
    NumberAnimation on phase {
        running: picture.visible && !DesktopStyle.reduceMotion
        from: 0; to: 2 * Math.PI; duration: 2400; loops: Animation.Infinite
    }
    MediaIndicator {
        anchors.centerIn: parent
        style: picture.value
        mediaSize: "large"
        foreground: picture.gold
        background: picture.background
        active: false
        playing: true
        sampleLevels: Array.from({length: 32}, (unused, index) =>
            0.5 + 0.32 * Math.sin(index * 1.35 + picture.phase) + 0.18 * Math.cos(index * 2.2 - picture.phase * 2))
    }
}
