pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import Eitr as Eitr
import "Snapshot.js" as Snapshot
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
    property var saveErrors: ({})
    readonly property bool saveError: {
        if (saveErrors[":load"]) return true
        if (gameId) return !!(saveErrors[gameId + ":save"] || saveErrors[gameId + ":clear"] || saveErrors[gameId + ":record"])
        return Object.keys(saveErrors).length > 0
    }
    function reportSaveError(name, operation, failed) {
        const key = (name || "") + ":" + operation
        const next = Object.assign({}, saveErrors)
        if (failed) next[key] = true
        else {
            delete next[key]
            if (operation === "save") delete next[(name || "") + ":clear"]
        }
        saveErrors = next
    }
    property bool keyboard: false
    readonly property bool compact: height<700
    readonly property int rowGap: compact ? 3 : Style.selectionRowGap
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
    property var saves: ({})
    property bool progress: false
    property double elapsed: 0
    property bool timing: false
    property bool rulesOpen: false
    property var pendingChange: null
    readonly property bool covered: rulesOpen || pendingChange!==null
    readonly property string gameId: ids[page] || ""
    readonly property bool ticking: timing && !covered && !result && (!arcade || !!game?.playing)
    signal save(string name,string data)
    readonly property alias sounds: player
    GameSounds { id: player }

    function duration() { return elapsed+(started ? Math.max(0,Date.now()-started) : 0) }
    onTickingChanged: {
        elapsed = duration()
        started = ticking ? Date.now() : 0
    }
    function begin() {
        progress = true
        timing = true
    }
    function sound(name) { sounds.play(name) }
    function finish(outcome,score) {
        if (!outcome || result) return
        result = outcome
        const verdict = score || outcome
        sound(verdict==="lost" ? (gameId==="mines" ? "boom" : "lose") : verdict==="draw" ? "draw" : "win")
        seconds = Math.floor(duration()/1000)
        flush()
        record(gameId,level,score || outcome,seconds,arcade ? game.points : 0)
    }
    function flush() {
        delay.stop()
        if (page<0 || !game) return
        const data = result ? null : Snapshot.pack(game,level,duration(),progress)
        const body = JSON.stringify(data)
        saves[gameId] = JSON.parse(body)
        save(gameId,body)
    }
    function clear() {
        timing = false
        progress = false
        elapsed = 0
        result = ""
        seconds = 0
        rulesOpen = false
        pendingChange = null
        keyboard = false
        forceActiveFocus()
    }
    function show(index) {
        if (index===page) { forceActiveFocus(); return }
        flush()
        clear()
        page = index
    }
    function openGame() {
        const data = saves[gameId]
        if (data) {
            level = data.level
            progress = data.progress
            elapsed = data.elapsed
            seconds = Math.floor(elapsed/1000)
            Snapshot.restore(game,data)
            timing = progress && (gameId!=="mines" || game.boardState.ready)
        } else {
            rulesOpen = data===undefined
            game.reset()
            if (rulesOpen) flush()
        }
    }
    function requestChange(key,value) {
        if (key && (key==="level" ? level : game[key])===value) return
        pendingChange = {key,value}
        forceActiveFocus()
        if (!progress || result) confirmChange()
    }
    function confirmChange() {
        const change = pendingChange
        if (change.key==="level") level = change.value
        else if (change.key) game[change.key] = change.value
        reset()
    }
    function reset() {
        clear()
        game.reset()
        flush()
    }
    function dismiss() {
        rulesOpen = false
        pendingChange = null
        forceActiveFocus()
    }
    function backHome() { if (page<0) closeRequested(); else show(-1) }
    Connections {
        target: windowView.page>=0 ? board.item : null
        ignoreUnknownSignals: true
        function onBoardStateChanged() {
            if (!windowView.result && !delay.running) delay.start()
        }
    }
    Timer {
        id: delay
        interval: 1800
        onTriggered: windowView.flush()
    }
    Timer {
        interval: 250; repeat: true; running: windowView.ticking
        onTriggered: windowView.seconds = Math.floor(windowView.duration()/1000)
    }
    Keys.onPressed: event => {
        if (covered) {
            if (event.key===Qt.Key_Escape) dismiss()
            else if (pendingChange && activate(event.key)) confirmChange()
            else if (rulesOpen) dialog.scrollRules(event.key)
        } else if (event.key===Qt.Key_Escape) backHome()
        else if (event.key===Qt.Key_M && !(game && game.modal)) sounds.toggle()
        else if (page>=0 && event.key===Qt.Key_N && !game.modal) requestChange("",null)
        else if (page>=0 && event.key===Qt.Key_U && game.canUndo && !result) game.undo()
        else if (page>=0 && event.key>=Qt.Key_1 && event.key<=Qt.Key_4 && !game.modal && gameId!=="sudoku")
            requestChange("level",event.key-Qt.Key_1)
        else if (game && game.key(event.key)) {
            keyboard = true
            forceActiveFocus()
        } else return
        event.accepted = true
    }
    ColumnLayout {
        enabled: !windowView.covered
        anchors.fill: parent
        anchors.margins: Style.padding
        spacing: 14
        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            GameButton {
                app: windowView
                visible: windowView.page>=0
                text: Eitr.I18n.tr("Games"); leadingIcon: ""; shortcut: "Esc"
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
                visible: windowView.page<0 && windowView.saveError
                color: windowView.alert
                text: Eitr.I18n.tr("Could not save game")
            }
            GameButton {
                app: windowView; flat: true; textSize: 18; shortcut: "M"
                Accessible.name: windowView.sounds.enabled ? Eitr.I18n.tr("Turn sound off") : Eitr.I18n.tr("Turn sound on")
                text: windowView.sounds.enabled ? "\u{F057E}" : "\u{F0581}"
                onClicked: { windowView.sounds.toggle(); windowView.forceActiveFocus() }
            }
            GameButton { app: windowView; text: "×"; shortcut: windowView.page<0 ? "Esc" : ""; textSize: 20; flat: true; onClicked: windowView.closeRequested() }
        }
        Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: windowView.edge }
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: Style.padding
            Loader {
                id: board
                Layout.fillWidth: true
                Layout.fillHeight: true
                Layout.minimumWidth: 0
                Layout.minimumHeight: 0
                clip: true
                sourceComponent: [home,chess,dama,mines,solitaire,sudoku,reversi,four,mahjong,snake,blocks,backgammon,go][windowView.page+1]
                onLoaded: {
                    if (windowView.page>=0) windowView.openGame()
                    windowView.forceActiveFocus()
                }
            }
            Loader {
                Layout.preferredWidth: 256
                Layout.fillHeight: true
                active: windowView.page>=0 && !!board.item?.reset
                visible: active
                sourceComponent: GameSidebar { app: windowView; game: board.item }
            }
        }
    }
    GameDialog { id: dialog; app: windowView; anchors.fill: parent; visible: windowView.covered }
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
