pragma ComponentBehavior: Bound
import QtQuick
import QtQml.WorkerScript
import QtQuick.Shapes
import Eitr as Eitr
import "Backgammon.js" as Rules

Item {
    id: game
    required property var app
    property var boardState
    property var history: []
    property int generation: 0
    property bool cube: false
    property int selected: -1
    property int cursor: 0
    readonly property bool modal: false
    readonly property bool canUndo: history.length>0
    readonly property bool thinking: !!boardState && !app.result && (boardState.offer ? boardState.offer>0 : boardState.turn<0)
    readonly property var moves: boardState ? boardState.choices.map(choice => choice.path[0]) : []
    readonly property var targets: moves.filter(move => move.from===selected).map(move => move.to)
    readonly property var options: selected<0 ? moves.map(move => move.from) : targets
    readonly property string statusText: !boardState ? "" : thinking ? Eitr.I18n.tr("Thinking…") :
        boardState.offer ? Eitr.I18n.tr("Double") :
        boardState.passed ? Eitr.I18n.tr("Opponent passed") : Eitr.I18n.tr("White to move")
    function resumeGame(state) {
        generation++
        updateState(state)
    }
    function reset() {
        generation++
        history = []
        updateState(Rules.initial(cube))
    }
    function updateState(next) {
        // Recompute only the visible roll. Earlier rolls can wait until Undo.
        if (!next.choices) next.choices = Rules.sequences(next.board,next.turn,next.dice,false)
        boardState = next
        selected = -1
        cursor = 0
        if (next.result) app.finish(next.result,next.result==="white" ? "won" : "lost")
        else if (thinking) worker.sendMessage({id:generation,state:next,level:app.level})
    }
    function commit(next) {
        if (app.result || thinking || next===boardState) return
        app.begin()
        if (!next.result) app.sound(Math.abs(next.board[24])+Math.abs(next.board[25])>
            Math.abs(boardState.board[24])+Math.abs(boardState.board[25]) ? "capture" : "move")
        history = history.concat([boardState])
        updateState(next)
        app.forceActiveFocus()
    }
    function undo() {
        if (!canUndo || app.result) return
        generation++
        const previous = history[history.length-1]
        history = history.slice(0,-1)
        updateState(previous)
    }
    function pick(pos) {
        if (thinking || app.result) return
        if (targets.includes(pos)) commit(Rules.play(boardState,selected,pos))
        else {
            selected = selected!==pos && moves.some(move => move.from===pos) ? pos : -1
            cursor = 0
        }
    }
    function roll() {
        if (thinking || app.result || boardState.offer) return
        if (boardState.dice.length) commit(Rules.pass(boardState))
        else {
            app.begin()
            app.sound("dice")
            updateState(Rules.roll(boardState))
        }
    }
    function key(code) {
        if (thinking || app.result) return false
        if (code===Qt.Key_Backspace) { selected = -1; cursor = 0 }
        else if (app.activate(code)) {
            if (boardState.offer) commit(Rules.respond(boardState,true))
            else if (options.length) pick(options[cursor])
            else roll()
        } else if (code===Qt.Key_Left || code===Qt.Key_Up) cursor = (cursor+options.length-1)%Math.max(1,options.length)
        else if (code===Qt.Key_Right || code===Qt.Key_Down) cursor = (cursor+1)%Math.max(1,options.length)
        else return false
        return true
    }
    WorkerScript {
        id: worker
        source: "Backgammon.js"
        onMessage: response => {
            if (response.id===game.generation && game.thinking) {
                game.app.begin()
                game.updateState(response.state)
            }
        }
    }
    Rectangle {
        anchors.centerIn: parent
        id: field
        readonly property int unit: Math.floor(Math.min(game.width/13,game.height/10))
        width: unit*13; height: unit*10
        radius: game.app.radius; color: game.app.surface; border.color: game.app.edge
        Rectangle {
            x: field.unit*6; width: field.unit; height: parent.height; color: game.app.back
        }
        Repeater {
            model: 26
            Item {
                id: stack
                required property int index
                readonly property bool upper: index>=12 && index!==24
                readonly property int col: index>=24 ? 6 : upper ? index-12 : 11-index
                readonly property int count: game.boardState ? game.boardState.board[index] : 0
                readonly property bool highlighted: game.selected===index || game.targets.includes(index)
                x: (col+(col>=6 && index<24 ? 1 : 0))*field.unit
                y: upper ? 0 : field.height-height
                width: field.unit; height: field.height*0.45
                Shape {
                    visible: stack.index<24
                    anchors.fill: parent
                    rotation: stack.upper ? 0 : 180
                    ShapePath {
                        strokeWidth: -1
                        fillColor: stack.highlighted ? Qt.alpha(game.app.accent,0.58) : Qt.alpha(stack.index%2 ? game.app.accent : game.app.foreground,0.29)
                        startX: 1; startY: 1
                        PathLine { x: stack.width-1; y: 1 }
                        PathLine { x: stack.width/2; y: stack.height }
                        PathLine { x: 1; y: 1 }
                    }
                }
                Repeater {
                    model: Math.abs(stack.count)
                    Stone {
                        required property int index
                        readonly property real gap: Math.min(width,(stack.height-width)/Math.max(1,Math.abs(stack.count)-1))
                        piece: Math.sign(stack.count); plain: true
                        width: field.unit*0.86; height: width; x: (stack.width-width)/2
                        y: stack.upper ? 3+index*gap : stack.height-3-width-index*gap
                    }
                }
                Rectangle {
                    anchors.fill: parent; radius: game.app.radius; color: "transparent"
                    border.color: game.app.accent
                    border.width: stack.highlighted || (game.app.keyboard && game.options[game.cursor]===stack.index) ? 3 : 0
                }
                MouseArea {
                    anchors.fill: parent
                    cursorShape: game.thinking || game.app.result ? Qt.ArrowCursor :
                        game.targets.includes(stack.index) ? Qt.PointingHandCursor :
                        game.moves.some(move => move.from===stack.index) ? Qt.OpenHandCursor :
                        game.selected>=0 ? Qt.ClosedHandCursor : Qt.ArrowCursor
                    onClicked: { game.app.keyboard = false; game.pick(stack.index) }
                }
            }
        }
        Row {
            anchors.centerIn: parent; spacing: 8
            Repeater {
                model: game.boardState ? game.boardState.dice : []
                Rectangle {
                    required property int modelData
                    width: field.unit*0.8; height: width; color: game.app.foreground; radius: game.app.radius
                    GameLabel {
                        app: game.app; anchors.centerIn: parent; font.pixelSize: parent.width*0.94
                        text: "⚀⚁⚂⚃⚄⚅"[parent.modelData-1]; color: game.app.background
                    }
                }
            }
        }
    }
    readonly property var metrics: !boardState ? [] : app.result ?
        [Eitr.I18n.tr("Score"), boardState.points || boardState.value] : cube ?
        [Eitr.I18n.tr("Doubling cube"), "×"+(boardState.offer ? boardState.value*2 : boardState.value)] : []
    readonly property var sideMetrics: !boardState ? [] : [
        Eitr.I18n.tr("Bear off"), Rules.borne(boardState.board,1), Rules.borne(boardState.board,-1),
        Eitr.I18n.tr("Pips"), Rules.pips(boardState.board,1), Rules.pips(boardState.board,-1)
    ]
    property Component actions: Component {
        Column {
            spacing: game.app.rowGap
            GameAction {
                leadingIcon: ""
                app: game.app; width: parent.width
                text: game.boardState && game.boardState.dice.length && !game.moves.length ? Eitr.I18n.tr("Pass") : Eitr.I18n.tr("Roll")
                available: !!game.boardState && !game.thinking && !game.app.result && !game.moves.length && !game.boardState.offer
                shortcut: available ? "Enter" : ""
                onClicked: game.roll()
            }
            GameAction {
                leadingIcon: ""
                app: game.app; width: parent.width; text: Eitr.I18n.tr("Bear off")
                available: !game.app.result && game.targets.includes(-1); selected: available
                shortcut: available && game.options[game.cursor]===-1 ? "Enter" : ""
                onClicked: game.pick(-1)
            }
            GameAction {
                leadingIcon: ""
                app: game.app; width: parent.width; visible: game.cube
                text: Eitr.I18n.tr("Double")
                available: !!game.boardState && !game.thinking && !game.app.result && Rules.canDouble(game.boardState)
                onClicked: game.commit(Rules.doubleOffer(game.boardState))
            }
            Repeater {
                model: !game.app.result && game.boardState && game.boardState.offer<0 ? [Eitr.I18n.tr("Accept"),Eitr.I18n.tr("Decline")] : []
                GameAction {
                    leadingIcon: index===0 ? "" : ""
                    required property int index
                    required property string modelData
                    app: game.app; width: parent.width; text: modelData
                    shortcut: index===0 ? "Enter" : ""
                    onClicked: game.commit(Rules.respond(game.boardState,index===0))
                }
            }
        }
    }
}
