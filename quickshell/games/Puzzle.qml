import QtQuick

Item {
    required property var app
    property var boardState
    property var history: []
    property int cursor: 0
    property int generation: 0
    property string statusText: ""
    readonly property bool modal: false
    readonly property bool canUndo: history.length>0
    signal restart()
    signal clearSelection()
    function reset() {
        generation++
        history = []
        cursor = 0
        clearSelection()
        restart()
    }
    property var soundFor: (previous,next) => "tick"
    function commit(next) {
        if (!next || next===boardState || app.result) return
        if (!next.result) app.sound(soundFor(boardState,next))
        history = history.concat([boardState])
        app.begin()
        boardState = next
        clearSelection()
        app.finish(next.result)
    }
    function undo() {
        if (!canUndo || app.result) return
        const previous = history[history.length-1]
        // Revealed information cannot be unlearned by undoing the move.
        if (boardState.hints!==undefined) previous.hints = boardState.hints
        if (boardState.shuffles!==undefined) previous.shuffles = boardState.shuffles
        history = history.slice(0,-1)
        boardState = previous
        clearSelection()
    }
}
