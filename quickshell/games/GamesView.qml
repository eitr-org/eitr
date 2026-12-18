pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import Eitr as Eitr
import "../desktop-bar/PanelStyle.js" as Style

Rectangle {
    id: windowView
    property color background: "#000000"
    property color foreground: "#e2eae2"
    property color accent: "#b9d77e"
    property color alert: "#dd777c"
    property string family: Style.fontFamily
    property real scaleFactor: 1.5
    radius: Style.cornerRadius * scaleFactor
    readonly property color surface: Qt.tint(background,Qt.alpha(foreground,0.063))
    readonly property color back: Qt.tint(background,Qt.alpha(accent,0.22))
    readonly property color edge: Qt.alpha(foreground,Style.dividerAlpha)
    readonly property var ids: ["chess","dama","mines","solitaire",
        "sudoku","reversi","four","mahjong","snake","blocks","backgammon","go"]
    readonly property var names: [Eitr.I18n.tr("Chess"),Eitr.I18n.tr("Dama"),Eitr.I18n.tr("Minesweeper"),Eitr.I18n.tr("Solitaire"),
        Eitr.I18n.tr("Sudoku"),
        Eitr.I18n.tr("Reversi"),
        Eitr.I18n.tr("Four in a Row"),
        Eitr.I18n.tr("Mahjong Solitaire"),
        Eitr.I18n.tr("Snake"),
        Eitr.I18n.tr("Falling blocks"),
        Eitr.I18n.tr("Backgammon"),
        Eitr.I18n.tr("Go")]
    readonly property var levels: [Eitr.I18n.tr("Easy"),Eitr.I18n.tr("Medium"),Eitr.I18n.tr("Hard"),Eitr.I18n.tr("Expert")]
    readonly property var results: ({"won":Eitr.I18n.tr("You won!"),"lost":Eitr.I18n.tr("Game over"),
        "black":Eitr.I18n.tr("Black wins"),"white":Eitr.I18n.tr("White wins"),"draw":Eitr.I18n.tr("Draw"),
        "stalemate":Eitr.I18n.tr("Stalemate"),"fifty":Eitr.I18n.tr("Fifty-move draw"),
        "repeat":Eitr.I18n.tr("Threefold repetition"),"material":Eitr.I18n.tr("Insufficient material")})
    property int page: -1
    property int level: 1
    property int seconds: 0
    property double started: 0
    property string result: ""
    property var records: ({})
    property bool saveError: false
    property bool keyboard: false
    readonly property bool arcade: ["snake","blocks"].includes(ids[page])
    readonly property var best: (records[ids[page]+"-"+level] || {})[arcade ? "high" : "best"]
    readonly property var game: board.item
    signal closeRequested()
    signal record(string name,int level,string outcome,int elapsed,int points)
    color: background
    focus: true
    function time(value) {
        return String(Math.floor(value/60)).padStart(2,"0")+":"+String(value%60).padStart(2,"0")
    }
    function activate(code) { return [Qt.Key_Return,Qt.Key_Enter,Qt.Key_Space].includes(code) }
    function begin() { if (!started && !result) started = Date.now() }
    function finish(outcome,score) {
        if (!outcome || result) return
        result = outcome
        if (started) seconds = Math.floor((Date.now()-started)/1000)
        record(ids[page],level,score || outcome,seconds,arcade ? game.points : 0)
    }
    function clear() {
        started = 0
        result = ""
        seconds = 0
        keyboard = false
        forceActiveFocus()
    }
    function show(index) {
        if (index===page) { forceActiveFocus(); return }
        clear()
        page = index
    }
    function reset() {
        clear()
        game.reset()
    }
    function backHome() { if (page<0) closeRequested(); else show(-1) }
    Timer {
        interval: 250; repeat: true; running: windowView.started>0 && !windowView.result
        onTriggered: windowView.seconds = Math.floor((Date.now()-windowView.started)/1000)
    }
    Keys.onPressed: event => {
        if (event.key===Qt.Key_Escape) backHome()
        else if (page>=0 && event.key===Qt.Key_N && !game.modal) reset()
        else if (page>=0 && event.key===Qt.Key_U && game.canUndo && !result) game.undo()
        else if (page>=0 && event.key>=Qt.Key_1 && event.key<=Qt.Key_4 && !game.modal && ids[page]!=="sudoku") {
            level = event.key-Qt.Key_1
            reset()
        } else if (game && game.key(event.key)) {
            keyboard = true
            forceActiveFocus()
        } else return
        event.accepted = true
    }
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: Style.padding
        spacing: 14
        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            GameButton {
                app: windowView
                visible: windowView.page>=0
                text: "← " + Eitr.I18n.tr("Games")
                onClicked: windowView.backHome()
            }
            GameLabel {
                app: windowView
                font.pixelSize: Style.headingSize
                font.bold: true
                text: windowView.page<0 ? Eitr.I18n.tr("Eitr Games") : windowView.names[windowView.page]
                Layout.fillWidth: true
            }
            GameLabel {
                app: windowView
                visible: windowView.page>=0
                text: Eitr.I18n.tr("Best") + "  " + (windowView.best===undefined ? "—" : windowView.arcade ? windowView.best : windowView.time(windowView.best))
                opacity: Style.secondaryTextOpacity
                Layout.rightMargin: 10
            }
            GameLabel {
                app: windowView
                visible: windowView.page>=0
                text: windowView.time(windowView.seconds)
                font.pixelSize: Style.headingSize
                font.bold: true
                Layout.rightMargin: 10
            }
            GameButton {
                app: windowView
                visible: windowView.page>=0 && windowView.ids[windowView.page]!=="mines" && !windowView.arcade
                text: Eitr.I18n.tr("Undo")
                available: !!windowView.game && !!windowView.game.canUndo && !windowView.result
                onClicked: { windowView.game.undo(); windowView.forceActiveFocus() }
            }
            GameButton {
                app: windowView; visible: windowView.page>=0
                text: Eitr.I18n.tr("New game")
                onClicked: windowView.reset()
            }
            GameButton { app: windowView; text: "×"; textSize: 20; flat: true; onClicked: windowView.closeRequested() }
        }
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: windowView.edge }
        RowLayout {
            visible: windowView.page>=0
            spacing: 6
            Repeater {
                model: windowView.levels
                GameButton {
                    required property int index
                    required property string modelData
                    app: windowView; text: modelData; selected: windowView.level===index
                    onClicked: { windowView.level = index; windowView.reset() }
                }
            }
            GameLabel {
                app: windowView
                color: windowView.result ? windowView.accent : windowView.foreground
                font.bold: !!windowView.result
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignRight
                wrapMode: Text.Wrap
                text: windowView.saveError ? Eitr.I18n.tr("Could not save results") :
                    windowView.results[windowView.result] || (windowView.game && windowView.game.statusText || "")
            }
        }
        Loader {
            id: board
            Layout.fillWidth: true
            Layout.fillHeight: true
            sourceComponent: [home,chess,dama,mines,solitaire,sudoku,reversi,four,mahjong,snake,blocks,backgammon,go][windowView.page+1]
            onLoaded: { if (windowView.page>=0) item.reset(); windowView.forceActiveFocus() }
        }
    }
    Component { id: sudoku; SudokuView { app: windowView } }
    Component { id: reversi; ReversiView { app: windowView } }
    Component { id: four; FourView { app: windowView } }
    Component { id: mahjong; MahjongView { app: windowView } }
    Component { id: snake; SnakeView { app: windowView } }
    Component { id: blocks; BlocksView { app: windowView } }
    Component { id: backgammon; BackgammonView { app: windowView } }
    Component { id: go; GoView { app: windowView } }
    Component { id: home; Home { app: windowView } }
    Component { id: chess; ChessView { app: windowView } }
    Component { id: dama; DamaView { app: windowView } }
    Component { id: mines; MinesView { app: windowView } }
    Component { id: solitaire; SolitaireView { app: windowView } }
}
