pragma ComponentBehavior: Bound
import QtQuick
import Eitr as Eitr
import "Mines.js" as Mines
import "../desktop-bar/PanelStyle.js" as Style

Item {
    id: field
    required property var app
    property var boardState: Mines.initial(1)
    property int cursor: 0
    readonly property bool canUndo: false
    readonly property bool modal: false
    readonly property var metrics: [Eitr.I18n.tr("Mines left"), boardState.mines-boardState.flags]
    function reset() {
        boardState = Mines.initial(app.level)
        cursor = 0
    }
    function click(pos,flag) {
        const next = Object.assign({},boardState)
        Mines.click(next,pos,flag)
        if (!next.result && (next.flags!==boardState.flags || next.remaining!==boardState.remaining))
            app.sound(next.flags!==boardState.flags ? "flag" : "tick")
        boardState = next
        if (boardState.ready) app.begin()
        else app.progress = boardState.flags>0
        app.finish(boardState.result)
    }
    function key(code) {
        if (code===Qt.Key_Left && cursor%boardState.cols) cursor--
        else if (code===Qt.Key_Right && cursor%boardState.cols<boardState.cols-1) cursor++
        else if (code===Qt.Key_Up && cursor>=boardState.cols) cursor-=boardState.cols
        else if (code===Qt.Key_Down && cursor+boardState.cols<boardState.cells.length) cursor+=boardState.cols
        else if (app.activate(code) || code===Qt.Key_F) click(cursor,code===Qt.Key_F)
        else return false
        return true
    }
    Grid {
        id: grid
        property int cell: Math.floor(Math.min(48,field.width/field.boardState.cols,field.height/field.boardState.rows))
        anchors.centerIn: parent
        columns: field.boardState.cols
        Repeater {
            model: field.boardState.cells.length
            Item {
                id: cell
                required property int index
                width: grid.cell; height: width
                readonly property var game: field.boardState
                readonly property bool opened: game.open[index]
                readonly property bool flagged: game.marked[index]
                readonly property int value: game.cells[index]
                readonly property bool exposed: game.result==="lost" && value<0
                Rectangle {
                    anchors.fill: parent; anchors.margins: 1
                    radius: Math.min(5,Style.controlRadius*field.app.scaleFactor)
                    color: cell.exposed && cell.index===cell.game.blast ? field.app.alert :
                        cell.opened ? field.app.surface : Qt.alpha(field.app.accent,mouse.containsMouse ? 0.48 : 0.25)
                    border.width: field.app.keyboard && field.cursor===cell.index ? 2 : 0
                    border.color: field.app.accent
                    GameLabel {
                        app: field.app; anchors.centerIn: parent
                        font.pixelSize: Math.round(grid.cell*0.53); font.bold: true
                        text: cell.flagged ? (field.app.result==="lost" && cell.value>=0 ? "×" : "⚑") :
                            cell.exposed ? "✹" : cell.opened && cell.value>0 ? cell.value : ""
                        color: cell.exposed && cell.index===cell.game.blast ? field.app.background :
                            cell.flagged || cell.value===3 ? field.app.alert :
                            cell.value===1 ? field.app.accent : field.app.foreground
                    }
                }
                MouseArea {
                    id: mouse
                    anchors.fill: parent
                    hoverEnabled: true
                    acceptedButtons: Qt.LeftButton | Qt.RightButton
                    cursorShape: !field.app.result && field.boardState && !field.boardState.open[cell.index] ?
                        Qt.PointingHandCursor : Qt.ArrowCursor
                    onClicked: event => {
                        field.app.keyboard = false
                        field.cursor = cell.index
                        field.click(cell.index,event.button===Qt.RightButton)
                    }
                }
            }
        }
    }
}
