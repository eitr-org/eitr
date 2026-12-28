pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr

Item {
    id: arcade
    required property var app
    property var boardState
    property bool playing: false
    property Component playfield
    property Component actions
    property string stats: ""
    readonly property int points: boardState ? boardState.score : 0
    readonly property bool canUndo: false
    readonly property bool modal: false
    readonly property string statusText: Eitr.I18n.tr("Score")+"  "+points
    signal tick()
    signal restart()
    function reset() { playing = false; restart() }
    function toggle() {
        if (app.result) return
        if (!playing) app.begin()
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
        running: arcade.playing && !arcade.app.result && !arcade.app.covered
        repeat: true
        onTriggered: arcade.tick()
    }
    Connections {
        target: arcade.Window.window
        function onActiveChanged() { if (!arcade.Window.window.active && arcade.playing) arcade.toggle() }
    }
    Loader { anchors.centerIn: parent; sourceComponent: arcade.playfield }
}
