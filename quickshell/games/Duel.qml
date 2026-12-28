pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr
import "../desktop-bar/PanelStyle.js" as Style

Item {
    id: duel
    required property var app
    property bool chess: false
    property bool discs: false
    property bool intersections: false
    property bool gravity: false
    property bool review: false
    property int columns: 8
    property int rows: columns
    property int startCell: 52
    property bool autoFlip: true
    property string missing: Eitr.I18n.tr("Stockfish unavailable")
    property var territory: []
    property var dead: []
    property int checkSquare: -1
    readonly property bool darkTheme: Style.luminance(app.background)<Style.luminance(app.foreground)
    readonly property int total: columns*rows
    property bool computer: true
    property bool english: false
    property int human: 1
    property bool flipped: false
    property bool unavailable: false
    property int generation: 0
    property int cursor: 52
    property var boardState
    property var history: []
    property var path: []
    property var targets: []
    property var promotions: []
    property string message: ""
    property Component actions
    property var metrics: []
    property var sideMetrics: []
    property var pieces: boardState ? boardState.board : []
    // Pointer shapes: a piece the player can pick up, and an empty point they can play on.
    property var grabbable: pos => false
    property var placeable: pos => targets.includes(pos)
    readonly property bool interactive: !!boardState && !app.result && !thinking && !modal && !(computer && unavailable)
    // Drag and drop: pressing a piece selects it (showing its moves like a click),
    // dropping it on a highlighted square plays there, anywhere else it goes back.
    property int dragFrom: -1
    property bool dragging: false
    property point dragPoint: Qt.point(0,0)
    readonly property int heldAt: path.length ? path[path.length-1] : -1
    function draggable(pos) { return interactive && (grabbable(pos) || (path.length>1 && pos===heldAt)) }
    function cursorAt(pos) {
        if (dragging) return Qt.ClosedHandCursor
        if (!interactive) return Qt.ArrowCursor
        if (targets.includes(pos) || (!path.length && placeable(pos))) return Qt.PointingHandCursor
        if (grabbable(pos)) return Qt.OpenHandCursor
        return path.length ? Qt.ClosedHandCursor : Qt.ArrowCursor
    }
    readonly property bool modal: promotions.length>0
    readonly property bool thinking: !!boardState && computer && boardState.turn!==human && !app.result && !review
    readonly property bool canUndo: undoIndex()>=0
    readonly property string statusText: unavailable && computer ? missing : review ? message :
        thinking ? Eitr.I18n.tr("Thinking…") : !boardState ? "" :
        boardState.turn>0 ? Eitr.I18n.tr("White to move") : Eitr.I18n.tr("Black to move")
    readonly property string notice: unavailable && computer ? Eitr.I18n.tr("Choose Two players") :
        review || thinking ? "" : message
    signal selected(int pos)
    signal promote(int index)
    signal requestMove()
    signal restart()
    function reset() {
        generation++
        path = []
        promotions = []
        history = []
        flipped = autoFlip && human<0 && computer
        cursor = startCell
        unavailable = false
        restart()
        if (thinking) requestMove()
    }
    function resumeGame(state) {
        cursor = startCell
        boardState = state
        generation++
        if (thinking) requestMove()
    }
    // The sound of a committed move, from the position before and after it.
    property var soundFor: (previous,next) => discs ? "disc" : "move"
    function commit(next) {
        app.begin()
        if (!next.result) app.sound(soundFor(boardState,next))
        history = history.concat([boardState])
        path = []
        promotions = []
        boardState = next
        if (next.result) end(next.result)
        else if (thinking) requestMove()
    }
    function end(result) {
        const winner = result==="white" ? 1 : result==="black" ? -1 : 0
        app.finish(result,!winner ? "draw" : !computer ? result : winner===human ? "won" : "lost")
    }
    function undoIndex() {
        let index = history.length-1
        while (computer && index>=0 && history[index].turn!==human) index--
        return index
    }
    function undo() {
        if (!canUndo || app.result) return
        generation++
        const keep = undoIndex()
        boardState = history[keep]
        history = history.slice(0,keep)
        path = []
        promotions = []
    }
    function pick(pos) {
        if (!boardState || app.result || thinking || modal || (computer && unavailable)) return
        selected(pos)
    }
    function key(code) {
        if (modal) {
            const index = [Qt.Key_Q,Qt.Key_R,Qt.Key_B,Qt.Key_N].indexOf(code)
            if (index>=0) promote(index)
            else if (code>=Qt.Key_1 && code<=Qt.Key_4) promote(code-Qt.Key_1)
            else if (app.activate(code)) promote(0)
            return true
        }
        if (code===Qt.Key_Left && cursor%columns) cursor--
        else if (code===Qt.Key_Right && cursor%columns<columns-1) cursor++
        else if (code===Qt.Key_Up && cursor>=columns) cursor-=columns
        else if (code===Qt.Key_Down && cursor<total-columns) cursor+=columns
        else if (app.activate(code)) pick(flipped ? total-1-cursor : cursor)
        else return false
        return true
    }
    Rectangle {
        id: frame
        anchors.centerIn: parent
        width: grid.width + 2
        height: grid.height + 2
        color: "transparent"
        border.width: 1
        border.color: Qt.alpha(duel.app.foreground, 0.24)
        Item {
            id: floating
            z: 2
            visible: duel.dragging && duel.dragFrom>=0
            width: grid.unit; height: grid.unit
            x: grid.x+duel.dragPoint.x-width/2; y: grid.y+duel.dragPoint.y-height/2
            readonly property var piece: duel.dragFrom>=0 ? duel.pieces[duel.dragFrom] : undefined
            ChessPiece {
                anchors.centerIn: parent
                width: parent.width*0.95; height: width
                code: duel.chess && floating.visible ? floating.piece : ""
            }
            Stone {
                anchors.centerIn: parent
                width: parent.width*0.8; height: width
                plain: duel.discs
                visible: !duel.chess && floating.visible
                piece: visible ? floating.piece : 0
            }
        }
        Grid {
            id: grid
            objectName: "board"
            anchors.centerIn: parent
            columns: duel.columns
            z: 0
            property int unit: Math.floor(Math.min((duel.height-2)/duel.rows,(duel.width-2)/duel.columns))
            Repeater {
                model: duel.total
                Rectangle {
                    id: tile
                    required property int index
                    readonly property int pos: duel.flipped ? duel.total-1-index : index
                    readonly property bool lifted: duel.dragging && duel.dragFrom===pos
                    readonly property bool dark: (index%duel.columns+Math.floor(index/duel.columns))%2===1
                    readonly property bool nearBackground: dark === duel.darkTheme
                    readonly property bool target: duel.targets.includes(pos)
                    readonly property bool checked: duel.checkSquare===pos
                    readonly property var piece: duel.pieces[pos]
                    readonly property bool occupied: !!piece && piece!=="."
                    readonly property color squareBase: duel.darkTheme
                        ? Qt.tint(duel.app.background,Qt.alpha(duel.app.foreground,dark ? 0.27 : 0.64))
                        : dark ? Qt.tint(duel.app.background,Qt.alpha(duel.app.foreground,0.56))
                               : Qt.tint(duel.app.background,Qt.alpha(duel.app.accent,0.05))
                    readonly property color base: duel.discs ? duel.app.back : squareBase
                    width: grid.unit; height: width
                    color: checked ? Qt.tint(base,Qt.alpha(duel.app.alert,0.58)) :
                        Qt.tint(base,Qt.alpha(duel.app.accent,duel.path.includes(pos) ? 0.72 :
                        duel.boardState && duel.boardState.last.includes(pos) ? 0.44 : mouse.containsMouse ? 0.24 : 0.04))
                    border.width: checked ? 3 : duel.discs && !duel.intersections && !duel.gravity ? 1 : 0
                    border.color: checked ? duel.app.alert : Qt.alpha(duel.app.foreground,0.16)
                    Rectangle {
                        visible: duel.gravity
                        anchors.centerIn: parent; width: parent.width*0.83; height: width; radius: width/2
                        color: duel.app.background
                        border.width: 1; border.color: Qt.alpha(duel.app.foreground,0.16)
                    }
                    Loader {
                        anchors.fill: parent
                        active: duel.intersections
                        sourceComponent: Component {
                            GoPoint {
                                app: duel.app; pos: tile.pos; size: duel.columns
                                owner: duel.territory[tile.pos] || 0
                            }
                        }
                    }
                    ChessPiece {
                        anchors.centerIn: parent
                        width: parent.width*0.9; height: width
                        opacity: tile.lifted ? 0.25 : 1
                        code: duel.chess && tile.occupied ? tile.piece : ""
                    }
                    Stone {
                        anchors.centerIn: parent
                        width: parent.width*(duel.intersections ? 0.94 : 0.77); height: width
                        plain: duel.discs
                        opacity: duel.dead.includes(tile.pos) || tile.lifted ? 0.3 : 1
                        visible: !duel.chess && tile.occupied
                        piece: visible ? tile.piece : 0
                    }
                    Rectangle {
                        visible: tile.target
                        anchors.centerIn: parent
                        width: tile.width*(tile.occupied ? 0.94 : 0.29); height: width; radius: width/2
                        color: tile.occupied ? "transparent" : duel.app.accent
                        border.width: tile.occupied ? 4 : 2
                        border.color: tile.occupied ? duel.app.accent :
                            duel.discs ? duel.app.background : (tile.dark ? "#f5f8f2" : "#17201c")
                    }
                    Rectangle {
                        anchors.fill: parent
                        color: "transparent"
                        border.width: duel.app.keyboard && duel.cursor===tile.index ? 3 : 0
                        border.color: duel.app.foreground
                    }
                    GameLabel {
                        app: duel.app; visible: duel.chess && tile.index%8===0
                        x: 3; y: 1; font.pixelSize: 11
                        text: 8-(tile.pos>>3)
                        color: tile.nearBackground ? duel.app.foreground : duel.app.background
                    }
                    GameLabel {
                        app: duel.app; visible: duel.chess && tile.index>=56
                        anchors.right: parent.right; anchors.bottom: parent.bottom; anchors.rightMargin: 3
                        font.pixelSize: 11; text: "abcdefgh"[tile.pos%8]
                        color: tile.nearBackground ? duel.app.foreground : duel.app.background
                    }
                    MouseArea {
                        id: mouse
                        anchors.fill: parent; hoverEnabled: true
                        cursorShape: duel.cursorAt(tile.pos)
                        property bool pickedOnPress: false
                        property point origin
                        onPressed: event => {
                            duel.app.keyboard = false
                            duel.cursor = tile.index
                            pickedOnPress = false
                            duel.dragFrom = duel.draggable(tile.pos) ? tile.pos : -1
                            origin = Qt.point(event.x,event.y)
                            if (duel.dragFrom>=0 && duel.heldAt!==tile.pos) {
                                duel.pick(tile.pos)
                                pickedOnPress = true
                            }
                        }
                        onPositionChanged: event => {
                            if (!pressed || duel.dragFrom<0) return
                            if (!duel.dragging && Math.abs(event.x-origin.x)+Math.abs(event.y-origin.y)<6) return
                            duel.dragging = true
                            duel.dragPoint = mapToItem(grid,event.x,event.y)
                        }
                        onReleased: event => {
                            if (duel.dragging) {
                                const point = mapToItem(grid,event.x,event.y)
                                const column = Math.floor(point.x/grid.unit), row = Math.floor(point.y/grid.unit)
                                duel.dragging = false
                                duel.dragFrom = -1
                                if (column<0 || row<0 || column>=duel.columns || row>=duel.rows) return
                                const index = row*duel.columns+column
                                const target = duel.flipped ? duel.total-1-index : index
                                if (duel.targets.includes(target)) {
                                    duel.cursor = index
                                    duel.pick(target)
                                }
                            } else {
                                duel.dragFrom = -1
                                if (!pickedOnPress) duel.pick(tile.pos)
                            }
                        }
                        onCanceled: { duel.dragging = false; duel.dragFrom = -1 }
                    }
                }
            }
        }
    }
}
