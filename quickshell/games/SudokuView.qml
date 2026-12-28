pragma ComponentBehavior: Bound
import QtQuick
import QtQml.WorkerScript
import Eitr as Eitr
import "Sudoku.js" as Sudoku

Puzzle {
    id: puzzle
    property bool pencil: false
    statusText: boardState ? "" : Eitr.I18n.tr("Thinking…")
    readonly property var metrics: boardState ? [Eitr.I18n.tr("Hints left"), boardState.hints,
        Eitr.I18n.tr("Filled"), boardState.board.filter(digit => !!digit).length+" / 81"] : []
    onRestart: {
        pencil = false
        boardState = null
        worker.sendMessage({level:app.level,id:generation})
    }
    WorkerScript {
        id: worker
        source: "Sudoku.js"
        onMessage: response => {
            if (response.id!==puzzle.generation) return
            puzzle.boardState = response.state
            puzzle.cursor = response.state.board.indexOf(0)
        }
    }
    soundFor: (previous,next) => next.hints<previous.hints ? "flag" : "tick"
    function enter(digit) {
        if (boardState) commit(Sudoku.enter(boardState,cursor,digit,pencil,false))
        app.forceActiveFocus()
    }
    function key(code) {
        if (!boardState || app.result) return false
        if (code===Qt.Key_Left && cursor%9) cursor--
        else if (code===Qt.Key_Right && cursor%9<8) cursor++
        else if (code===Qt.Key_Up && cursor>=9) cursor-=9
        else if (code===Qt.Key_Down && cursor<72) cursor+=9
        else if (code>=Qt.Key_0 && code<=Qt.Key_9) enter(code-Qt.Key_0)
        else if (code===Qt.Key_Delete || code===Qt.Key_Backspace) enter(0)
        else if (code===Qt.Key_P) pencil = !pencil
        else if (code===Qt.Key_H) commit(Sudoku.hint(boardState,cursor))
        else return false
        return true
    }
    Rectangle {
        anchors.centerIn: parent
        width: grid.width; height: grid.height
        color: Qt.alpha(puzzle.app.foreground,0.22)
        Grid {
            id: grid
            columns: 9
            readonly property int unit: Math.floor(Math.min(puzzle.height,puzzle.width)/9)
            Repeater {
                model: puzzle.boardState ? 81 : 0
                Item {
                    id: cell
                    required property int index
                    readonly property var puzzleState: puzzle.boardState
                    readonly property int digit: puzzleState ? puzzleState.board[index] : 0
                    readonly property bool current: puzzle.cursor===index
                    readonly property bool conflict: !!puzzleState && Sudoku.conflict(puzzleState.board,index)
                    width: grid.unit; height: width
                    Rectangle {
                        anchors.fill: parent
                        anchors.leftMargin: cell.index%3===0 ? 2 : 0.5
                        anchors.topMargin: Math.floor(cell.index/9)%3===0 ? 2 : 0.5
                        anchors.rightMargin: cell.index%3===2 ? 2 : 0.5
                        anchors.bottomMargin: Math.floor(cell.index/9)%3===2 ? 2 : 0.5
                        color: cell.conflict ? Qt.alpha(puzzle.app.alert,0.24) : cell.current ? puzzle.app.back :
                            cell.digit && cell.puzzleState.board[puzzle.cursor]===cell.digit ? Qt.alpha(puzzle.app.accent,0.13) :
                            mouse.containsMouse ? puzzle.app.edge : puzzle.app.surface
                        border.width: cell.current ? 2 : 0; border.color: puzzle.app.accent
                    }
                    GameLabel {
                        app: puzzle.app; anchors.centerIn: parent; font.pixelSize: grid.unit*0.49
                        font.bold: !!cell.puzzleState && !!cell.puzzleState.givens[cell.index]
                        color: cell.conflict ? puzzle.app.alert : font.bold ? puzzle.app.foreground : puzzle.app.accent
                        text: cell.digit || ""
                    }
                    Grid {
                        anchors.centerIn: parent; columns: 3
                        Repeater {
                            model: cell.puzzleState && cell.puzzleState.notes[cell.index] ? 9 : 0
                            GameLabel {
                                required property int index
                                app: puzzle.app; width: grid.unit*0.27; height: width
                                horizontalAlignment: Text.AlignHCenter; font.pixelSize: grid.unit*0.21
                                text: cell.puzzleState && (cell.puzzleState.notes[cell.index] & (2<<index)) ? index+1 : ""
                            }
                        }
                    }
                    MouseArea {
                        id: mouse
                        anchors.fill: parent; hoverEnabled: true
                        cursorShape: cell.puzzleState && !cell.puzzleState.givens[cell.index] && !puzzle.app.result ?
                            Qt.PointingHandCursor : Qt.ArrowCursor
                        onClicked: { puzzle.cursor = cell.index; puzzle.app.forceActiveFocus() }
                    }
                }
            }
        }
    }
    function resumeGame(state) {
        boardState = state
        cursor = Math.max(0,state.board.indexOf(0))
    }
    property Component actions: Component {
        Column {
            id: pad; spacing: puzzle.app.rowGap
            visible: !!puzzle.boardState
            Grid {
                columns: 3; spacing: 6
                Repeater {
                    model: 9
                    GameButton {
                        required property int index
                        app: puzzle.app; width: (pad.width-12)/3; height: puzzle.app.compact ? 32 : 40; available: !puzzle.app.result; textSize: 18; text: index+1
                        onClicked: puzzle.enter(index+1)
                    }
                }
            }
            GameAction {
                leadingIcon: ""; app: puzzle.app; text: Eitr.I18n.tr("Pencil marks"); shortcut: "P"
                available: !puzzle.app.result; selected: puzzle.pencil; onClicked: { puzzle.pencil = !puzzle.pencil; puzzle.app.forceActiveFocus() }
            }
            GameAction { leadingIcon: ""; app: puzzle.app; text: Eitr.I18n.tr("Erase"); shortcut: "0"; available: !puzzle.app.result; onClicked: puzzle.enter(0) }
            GameAction {
                leadingIcon: ""; app: puzzle.app; text: Eitr.I18n.tr("Hint"); shortcut: "H"
                available: !!puzzle.boardState && puzzle.boardState.hints>0 && !puzzle.app.result
                onClicked: puzzle.commit(Sudoku.hint(puzzle.boardState,puzzle.cursor))
            }
        }
    }
}
