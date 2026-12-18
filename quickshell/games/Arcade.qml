pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr

Item {
    id: arcade
    required property var app
    property var boardState
    property bool playing: false
    property double pausedAt: 0
    property Component playfield
    property Component details
    readonly property int points: boardState ? boardState.score : 0
    readonly property bool canUndo: false
    readonly property bool modal: false
    readonly property string statusText: Eitr.I18n.tr("Score")+"  "+points
    signal tick()
    signal restart()
    function reset() { playing = false; pausedAt = 0; restart() }
    function toggle() {
        if (app.result) return
        if (playing) {
            pausedAt = Date.now()
            app.started = 0
        } else {
            app.begin()
            if (pausedAt) app.started-=app.seconds*1000
        }
        playing = !playing
        app.forceActiveFocus()
    }
    function updateGame(next) {
        boardState = next
        if (next.result) {
            playing = false
            app.finish(next.result)
        }
    }
    Timer {
        interval: arcade.boardState ? arcade.boardState.interval : 1000
        running: arcade.playing && !arcade.app.result
        repeat: true
        onTriggered: arcade.tick()
    }
    Connections {
        target: arcade.Window.window
        function onActiveChanged() { if (!arcade.Window.window.active && arcade.playing) arcade.toggle() }
    }
    Row {
        anchors.centerIn: parent; spacing: 32
        Loader {
            sourceComponent: arcade.playfield
            anchors.verticalCenter: parent.verticalCenter
        }
        Column {
            width: 208; spacing: 14; anchors.verticalCenter: parent.verticalCenter
            GameLabel { app: arcade.app; text: Eitr.I18n.tr("Score"); opacity: 0.75 }
            GameLabel { app: arcade.app; text: arcade.points; font.bold: true; font.pixelSize: 32; color: arcade.app.accent }
            Rectangle { width: parent.width; height: 1; color: arcade.app.edge }
            Loader { sourceComponent: arcade.details; width: parent.width }
            GameButton {
                app: arcade.app; width: parent.width; available: !arcade.app.result
                text: (arcade.playing ? Eitr.I18n.tr("Pause") : arcade.pausedAt ? Eitr.I18n.tr("Resume") : Eitr.I18n.tr("Start"))+"  P"
                onClicked: arcade.toggle()
            }
        }
    }
}
