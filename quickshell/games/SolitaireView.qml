pragma ComponentBehavior: Bound
import QtQuick
import QtQml.WorkerScript
import Eitr as Eitr
import "Solitaire.js" as Game

Item {
    id: table
    required property var app
    property var boardState
    property var history: []
    property var solution: []
    property int generation: 0
    property int cursor: 7
    property int depth: 0
    property int selected: -1
    property int start: -1
    property int suggested: -1
    property bool stuck: false
    property bool dragging: false
    property point origin
    property point delta
    readonly property bool modal: false
    readonly property bool canUndo: !!history.length
    readonly property string statusText: !boardState ? Eitr.I18n.tr("Finding a solvable deal…") :
        stuck ? Eitr.I18n.tr("No moves left") : ""
    readonly property var metrics: !boardState ? [] : [
        Eitr.I18n.tr("Moves"), boardState.moves,
        Eitr.I18n.tr("Pass"), boardState.pass+" / "+(boardState.passes || "∞")
    ]
    readonly property real step: Math.min(width/7,(height-58)/3.75)
    readonly property real cardWidth: step*0.83
    readonly property real cardHeight: cardWidth*1.36
    readonly property real topRow: cardHeight+18
    readonly property real inset: (width-7*step)/2+(step-cardWidth)/2
    function reset() {
        generation++
        boardState = null
        history = []
        cursor = 7
        clear()
        request()
    }
    function request() { worker.sendMessage({id:generation,level:app.level}) }
    WorkerScript {
        id: worker
        source: "Solitaire.js"
        onMessage: response => {
            if (response.id!==table.generation) return
            if (!response.deal) { table.request(); return }
            table.boardState = response.deal.state
            table.solution = response.deal.solution
            table.app.sound("deal")
        }
    }
    function clear() {
        selected = start = suggested = -1
        stuck = dragging = false
        depth = 0
    }
    function undo() {
        const prior = history[history.length-1]
        boardState = prior.boardState
        solution = prior.solution
        history = history.slice(0,-1)
        clear()
    }
    function play(move) {
        history = history.concat([{boardState:boardState,solution:solution}])
        app.begin()
        solution = Game.continuation(solution,move)
        boardState = Game.finish(Game.apply(boardState,move))
        if (!boardState.result) app.sound("card")
        clear()
        app.finish(boardState.result)
    }
    function hint() {
        clear()
        const move = Game.hint(boardState,solution)
        if (!move) { stuck = true; return }
        selected = cursor = move.from
        start = move.from===7 ? boardState.piles[7].length-1 : move.index
        suggested = move.to
        app.forceActiveFocus()
    }
    function pick(col,index) {
        if (!boardState || app.result) return
        cursor = col
        if (col===7) {
            clear()
            if (Game.canDraw(boardState)) play({from:7,to:8})
        } else if (selected>=0 && Game.valid(boardState,selected,start,col)) {
            play({from:selected,index:start,to:col})
        } else {
            const same = selected===col && index===start
            clear()
            if (!same && Game.source(boardState,col,index)) { selected = col; start = index }
        }
    }
    function home(col) {
        if (!boardState || app.result || col===7) return
        const move = Game.foundation(boardState,col)
        if (move) play(move)
    }
    function key(code) {
        if (!boardState || app.result) return false
        if (code===Qt.Key_H) hint()
        else if (code===Qt.Key_D) pick(7,0)
        else if (code===Qt.Key_F) home(cursor)
        else if (app.activate(code)) pick(cursor,boardState.piles[cursor].length-1-depth)
        else if (code===Qt.Key_Left || code===Qt.Key_Right) {
            cursor = (cursor+(code===Qt.Key_Left ? 12 : 1))%13
            depth = 0
        } else if (code===Qt.Key_Up && cursor<7) {
            depth = Math.max(0,Math.min(boardState.piles[cursor].length-boardState.hidden[cursor]-1,depth+1))
        } else if (code===Qt.Key_Down) depth = Math.max(0,depth-1)
        else return false
        return true
    }
    function xpos(col) { return inset+step*(col<7 ? col : col===7 ? 0 : col===8 ? 1 : col-6) }
    function drop(point) {
        if (point.y<0 || point.y>height) return -1
        const col = Math.floor((point.x-inset+step*0.085)/step)
        if (col<0 || col>6) return -1
        return point.y>=topRow-9 ? col : col>=3 ? col+6 : -1
    }
    Repeater {
        model: table.boardState ? 13 : 0
        Item {
            id: pile
            required property int index
            readonly property var cards: table.boardState ? table.boardState.piles[index] : []
            readonly property int hidden: table.boardState && index<7 ? table.boardState.hidden[index] : 0
            readonly property real cover: Math.min(17,table.cardWidth*0.14)
            readonly property real gap: Math.min(table.cardWidth*0.27,
                (table.height-table.topRow-table.cardHeight-4-hidden*cover)/Math.max(1,cards.length-hidden-1))
            x: table.xpos(index)
            y: index<7 ? table.topRow : 0
            z: index===table.selected ? 2 : 0
            width: table.cardWidth
            height: table.cardHeight
            Rectangle {
                anchors.fill: parent
                radius: table.app.radius
                color: table.app.surface
                border.color: pile.index===table.suggested || pile.index===table.selected ||
                    (table.app.keyboard && pile.index===table.cursor) ? table.app.accent : table.app.edge
                border.width: 2
                GameLabel {
                    app: table.app
                    anchors.centerIn: parent
                    font.pixelSize: 32
                    color: pile.index>=9 && pile.index%2===0 ? table.app.alert : table.app.accent
                    opacity: 0.6
                    text: pile.index>=9 ? ["♠","♥","♣","♦"][pile.index-9] :
                        pile.index===7 && table.boardState && Game.canDraw(table.boardState) ? "↻" : ""
                }
                MouseArea {
                    anchors.fill: parent
                    cursorShape: table.dragging ? Qt.ClosedHandCursor : Qt.PointingHandCursor
                    onClicked: table.pick(pile.index,-1)
                }
            }
            Repeater {
                model: pile.cards.length
                PlayingCard {
                    id: card
                    required property int index
                    app: table.app
                    width: table.cardWidth
                    value: pile.cards[index] || 0
                    faceDown: pile.index===7 || index<pile.hidden
                    readonly property int offset: pile.cards.length-1-index
                    readonly property bool moving: table.dragging && pile.index===table.selected && index>=table.start
                    visible: pile.index<7 || offset===0 || (pile.index===8 && offset<table.boardState.draw)
                    x: (pile.index===8 ? (Math.min(table.boardState.draw,pile.cards.length)-1-offset)*width*0.48 : 0) +
                        (moving ? table.delta.x : 0)
                    y: (pile.index<7 ? Math.min(index,pile.hidden)*pile.cover+Math.max(0,index-pile.hidden)*pile.gap : 0) +
                        (moving ? table.delta.y : 0)
                    selected: (pile.index===table.selected && index>=table.start) ||
                        (table.app.keyboard && table.cursor===pile.index && table.depth===offset) ||
                        (table.suggested===pile.index && !offset)
                    MouseArea {
                        anchors.fill: parent
                        cursorShape: table.dragging ? Qt.ClosedHandCursor : pile.index===7 ? Qt.PointingHandCursor :
                            !table.app.result && table.boardState && Game.source(table.boardState,pile.index,card.index) ?
                            Qt.OpenHandCursor : Qt.ArrowCursor
                        onPressed: event => {
                            table.app.keyboard = false
                            table.origin = mapToItem(table,event.x,event.y)
                        }
                        onPositionChanged: event => {
                            if (!pressed || table.app.result || !Game.source(table.boardState,pile.index,card.index)) return
                            const point = mapToItem(table,event.x,event.y)
                            const dx = point.x-table.origin.x, dy = point.y-table.origin.y
                            if (!table.dragging && Math.abs(dx)+Math.abs(dy)<6) return
                            table.selected = pile.index
                            table.start = card.index
                            table.delta = Qt.point(dx,dy)
                            table.dragging = true
                        }
                        onCanceled: table.clear()
                        onReleased: event => {
                            if (table.dragging) {
                                const to = table.drop(mapToItem(table,event.x,event.y))
                                table.dragging = false
                                if (Game.valid(table.boardState,pile.index,card.index,to))
                                    table.play({from:pile.index,index:card.index,to:to})
                                else table.clear()
                            } else table.pick(pile.index,card.index)
                        }
                        onDoubleClicked: event => {
                            if (pile.index!==7 && card.offset===0) table.home(pile.index)
                            event.accepted = true
                        }
                    }
                }
            }
        }
    }
    property Component actions: Component {
        GameAction {
            app: table.app; text: Eitr.I18n.tr("Hint"); shortcut: "H"; leadingIcon: ""
            available: !!table.boardState && !table.app.result
            onClicked: table.hint()
        }
    }
}
