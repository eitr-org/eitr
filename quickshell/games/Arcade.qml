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
    property var extraMetrics: []
    readonly property var metrics: [Eitr.I18n.tr("Score"), points].concat(extraMetrics)
    readonly property int points: boardState ? boardState.score : 0
    readonly property bool canUndo: false
    readonly property bool modal: false
    readonly property string statusText: !playing && app.progress ? Eitr.I18n.tr("Paused") : ""
    signal tick()
    signal restart()
    function reset() { playing = false; restart() }
    function toggle() {
        if (app.result) return
        if (!playing) app.begin()
        playing = !playing
        app.forceActiveFocus()
    }
    property var soundFor: (previous,next) => ""
    function updateGame(next) {
        const sound = boardState && !next.result ? soundFor(boardState,next) : ""
        if (sound) app.sound(sound)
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
