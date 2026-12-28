pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr
import "Mahjong.js" as Mahjong

Puzzle {
    id: puzzle
    property int kind: 0
    property int selected: -1
    property var marked: []
    readonly property var freeTiles: boardState ? Mahjong.available(boardState.tiles,boardState.board) : []
    readonly property var hintPair: boardState ? Mahjong.hint(boardState) : []
    statusText: boardState && !hintPair.length ? Eitr.I18n.tr("No pairs") : ""
    readonly property var metrics: boardState ? [Eitr.I18n.tr("Pairs left"), boardState.left/2,
        Eitr.I18n.tr("Shuffles left"), boardState.shuffles] : []
    onRestart: { boardState = Mahjong.initial(kind,app.level); cursor = freeTiles[0] }
    onClearSelection: { selected = -1; marked = [] }
    soundFor: (previous,next) => next.left<previous.left ? "tile" : "deal"
    function pick(pos) {
        if (!freeTiles.includes(pos) || app.result) return
        marked = []
        cursor = pos
        if (Mahjong.matches(boardState,selected,pos)) {
            commit(Mahjong.remove(boardState,selected,pos))
            cursor = freeTiles[0] || 0
        } else selected = selected===pos ? -1 : pos
    }
    function key(code) {
        const reverse = code===Qt.Key_Left || code===Qt.Key_Up
        if (!freeTiles.length) return false
        if (reverse || code===Qt.Key_Right || code===Qt.Key_Down)
            cursor = freeTiles[(freeTiles.indexOf(cursor)+freeTiles.length+(reverse ? -1 : 1))%freeTiles.length]
        else if (app.activate(code)) pick(cursor)
        else if (code===Qt.Key_H) marked = hintPair
        else if (code===Qt.Key_S) commit(Mahjong.shuffle(boardState))
        else return false
        return true
    }
    function resumeGame(state) {
        const tiles = Mahjong.layout(kind)
        for (const previous of history) previous.tiles = tiles
        state.tiles = tiles
        boardState = state
        cursor = freeTiles[0] || 0
    }
    property Component actions: Component {
        Column {
            spacing: puzzle.app.rowGap
            GameAction {
                leadingIcon: ""
                app: puzzle.app; text: Eitr.I18n.tr("Hint"); shortcut: "H"; available: !!puzzle.hintPair.length
                onClicked: puzzle.marked = puzzle.hintPair
            }
            GameAction {
                leadingIcon: ""
                app: puzzle.app; text: Eitr.I18n.tr("Shuffle"); shortcut: "S"
                available: !!puzzle.boardState && !!puzzle.boardState.shuffles && !puzzle.app.result
                onClicked: puzzle.commit(Mahjong.shuffle(puzzle.boardState))
            }
        }
    }
    Item {
        anchors.fill: parent
        readonly property real unit: Math.floor(Math.min(width/[15.5,11,9][puzzle.kind],height/[10,8,6][puzzle.kind]))
        id: grid
        Repeater {
            model: puzzle.boardState ? puzzle.boardState.tiles.length : 0
            MahjongTile {
                id: tile
                required property int index
                readonly property var slot: puzzle.boardState && puzzle.boardState.tiles[index]
                readonly property bool free: puzzle.freeTiles.includes(index)
                app: puzzle.app
                face: slot ? puzzle.boardState.board[index] : -1
                visible: face>=0
                width: grid.unit; height: width*1.2
                x: slot ? grid.width/2+(slot.x-15)*width/2-slot.z*5 : 0
                y: slot ? grid.height/2+(slot.y-8)*height/2-slot.z*6 : 0
                z: slot ? slot.z : 0
                raised: free
                marked: puzzle.marked.includes(index) || puzzle.selected===index || (puzzle.app.keyboard && puzzle.cursor===index) || (free && mouse.containsMouse)
                MouseArea {
                    id: mouse
                    anchors.fill: parent; hoverEnabled: true; cursorShape: tile.free ? Qt.PointingHandCursor : Qt.ArrowCursor
                    onClicked: { puzzle.app.keyboard = false; puzzle.pick(tile.index) }
                }
            }
        }
    }
}
