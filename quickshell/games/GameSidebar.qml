pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls.Basic
import Eitr as Eitr
import "../desktop-bar" as Desktop
import "../desktop-bar/PanelStyle.js" as Style

Flickable {
    id: panel
    required property var app
    required property var game
    readonly property string name: app.gameId
    readonly property bool duel: game.computer !== undefined
    readonly property bool compact: height<600
    clip: true
    contentWidth: width
    contentHeight: body.height
    boundsBehavior: Flickable.StopAtBounds
    ScrollBar.vertical: ScrollBar { policy: panel.contentHeight>panel.height ? ScrollBar.AsNeeded : ScrollBar.AlwaysOff }
    Connections {
        target: panel.Window.window
        function onActiveFocusItemChanged() {
            const item = panel.Window.window.activeFocusItem
            for (let ancestor=item; ancestor; ancestor=ancestor.parent) {
                if (ancestor!==body) continue
                const top = item.mapToItem(body,0,0).y
                panel.contentY = Math.max(0,Math.min(panel.contentHeight-panel.height,top-8,
                    Math.max(panel.contentY,top+item.height+8-panel.height)))
                break
            }
        }
    }
    component Caption: GameLabel {
        app: panel.app
        font.pixelSize: Style.captionSize
        opacity: Style.secondaryTextOpacity
    }
    component Section: Row {
        required property string title
        width: parent.width
        spacing: 10
        GameLabel {
            id: heading
            app: panel.app
            text: parent.title
            color: panel.app.accent
            font.bold: true
            height: panel.compact ? 18 : 26
        }
        Rectangle { width: parent.width-heading.width-10; anchors.verticalCenter: heading.verticalCenter; height: 1; color: panel.app.edge }
    }
    component Choice: Desktop.ChoiceDropdown {
        required property string setting
        foreground: panel.app.foreground
        background: panel.app.background
        gold: panel.app.accent
        compact: panel.compact
        floatingLabel: Eitr.I18n.tr("Difficulty")
        current: String(setting==="level" ? panel.app.level : panel.game[setting])
        onChosen: value => {
            const selected = value==="true" || value==="false" ? value==="true" : Number(value)
            Qt.callLater(panel.app.requestChange,setting,selected)
        }
        onExpandedChanged: if (!expanded) Qt.callLater(panel.app.forceActiveFocus)
    }
    component Segments: Desktop.ChoiceSegmented {
        height: panel.compact ? 30 : Style.selectionRowHeight
        foreground: panel.app.foreground
        background: panel.app.background
        gold: panel.app.accent
    }
    Column {
        id: body
        width: panel.width
        spacing: panel.compact ? 3 : panel.name==="go" && panel.game.computer ? 4 : 7
        Rectangle {
            width: parent.width
            height: status.height+(panel.compact ? 10 : 22)
            color: panel.app.surface
            radius: panel.app.radius
            border.color: panel.app.edge
            Column {
                id: status
                width: parent.width-24
                anchors.centerIn: parent
                spacing: panel.compact ? 3 : 6
                GameLabel {
                    app: panel.app
                    width: parent.width
                    wrapMode: Text.Wrap
                    font.bold: true
                    visible: !!text
                    font.pixelSize: Style.headingSize
                    color: panel.app.result ? panel.app.accent : panel.app.foreground
                    text: panel.app.results[panel.app.result] || panel.game.statusText || ""
                }
                GameLabel {
                    app: panel.app; width: parent.width; wrapMode: Text.Wrap
                    visible: !!text
                    text: [panel.app.result && panel.app.arcade ? panel.game.statusText : "", panel.game.stats]
                        .filter(value => !!value).join("   ")
                }
                RowLayout {
                    id: sides
                    readonly property var counts: panel.game.counts || []
                    visible: counts.length>0
                    width: parent.width
                    spacing: 6
                    Caption {
                        Layout.fillWidth: true
                        wrapMode: Text.Wrap
                        text: sides.counts[0] || ""
                    }
                    GameLabel {
                        app: panel.app
                        font.pixelSize: Style.captionSize
                        text: !sides.visible ? "" : Eitr.I18n.tr("White")+" "+sides.counts[1]+
                            " · "+Eitr.I18n.tr("Black")+" "+sides.counts[2]
                    }
                }
                GridLayout {
                    id: metrics
                    width: parent.width
                    visible: cells.count>0
                    columns: panel.name==="backgammon" ? 3 : 2
                    columnSpacing: 10
                    rowSpacing: 4
                    Repeater {
                        id: cells
                        model: panel.game.metrics || []
                        GameLabel {
                            required property int index
                            required property var modelData
                            app: panel.app
                            readonly property bool label: index%metrics.columns===0
                            Layout.fillWidth: label
                            Layout.alignment: label ? Qt.AlignLeft : Qt.AlignRight
                            wrapMode: Text.Wrap
                            font.bold: !label && (metrics.columns===2 || index>=metrics.columns)
                            text: modelData
                        }
                    }
                }
                Loader { width: parent.width; visible: !!sourceComponent; sourceComponent: panel.game.details || null }
                Rectangle { width: parent.width; height: 1; color: panel.app.edge }
                Item {
                    width: parent.width; height: 22
                    GameLabel {
                        app: panel.app; font.bold: true
                        anchors.verticalCenter: parent.verticalCenter
                        text: "  "+panel.app.time(panel.app.seconds)
                    }
                    Caption {
                        anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
                        text: Eitr.I18n.tr("Best")+"  "+(panel.app.best===undefined ? "—" :
                            panel.app.arcade ? panel.app.best : panel.app.time(panel.app.best))
                    }
                }
                GameLabel {
                    app: panel.app; visible: panel.app.saveError
                    width: parent.width; wrapMode: Text.Wrap; color: panel.app.alert
                    text: Eitr.I18n.tr("Could not save game")
                }
            }
        }
        Section { title: Eitr.I18n.tr("Setup") }
        Choice {
            objectName: "difficulty"
            setting: "level"
            choices: panel.app.levels.map((label,index) => ({value:index,label}))
        }
        Caption { visible: panel.duel; text: Eitr.I18n.tr("Opponent") }
        Segments {
            visible: panel.duel
            choices: [{value:true,label:Eitr.I18n.tr("Computer")},{value:false,label:Eitr.I18n.tr("Two players")}]
            current: String(panel.game.computer)
            onChosen: value => panel.app.requestChange("computer",value==="true")
        }
        Caption { visible: !!panel.game.computer; text: Eitr.I18n.tr("Play as") }
        Segments {
            visible: !!panel.game.computer
            choices: [{value:1,label:Eitr.I18n.tr("White")},{value:-1,label:Eitr.I18n.tr("Black")}]
            current: String(panel.game.human)
            onChosen: value => panel.app.requestChange("human",Number(value))
        }
        Choice {
            visible: panel.name==="dama"
            setting: "english"
            floatingLabel: Eitr.I18n.tr("Rules")
            choices: [{value:false,label:Eitr.I18n.tr("Brazilian Dama")},{value:true,label:Eitr.I18n.tr("English Checkers")}]
        }
        Choice {
            visible: panel.name==="mahjong"
            setting: "kind"
            floatingLabel: Eitr.I18n.tr("Layout")
            choices: [Eitr.I18n.tr("Turtle"),Eitr.I18n.tr("Island"),Eitr.I18n.tr("Bridge")].map((label,index) => ({value:index,label}))
        }
        Choice {
            visible: panel.name==="go"
            setting: "sizeChoice"
            floatingLabel: Eitr.I18n.tr("Board size")
            choices: [9,13,19].map(size => ({value:size,label:size+"×"+size}))
        }
        Choice {
            visible: panel.name==="go"
            setting: "chinese"
            floatingLabel: Eitr.I18n.tr("Scoring")
            choices: [{value:false,label:Eitr.I18n.tr("Japanese scoring")},{value:true,label:Eitr.I18n.tr("Chinese scoring")}]
        }
        Caption { visible: panel.name==="solitaire"; text: Eitr.I18n.tr("Draw cards") }
        Segments {
            visible: panel.name==="solitaire"
            choices: ["1","3"]
            current: panel.app.level===0 ? "1" : "3"
            // Draw count is part of the level, including its pass and deal guarantees.
            onChosen: value => {
                if (value!==current) panel.app.requestChange("level",value==="1" ? 0 : 1)
            }
        }
        Caption { visible: panel.name==="backgammon"; text: Eitr.I18n.tr("Doubling cube") }
        Segments {
            visible: panel.name==="backgammon"
            choices: [{value:false,label:Eitr.I18n.tr("Off")},{value:true,label:Eitr.I18n.tr("On")}]
            current: String(panel.game.cube)
            onChosen: value => panel.app.requestChange("cube",value==="true")
        }
        Section { title: Eitr.I18n.tr("Actions") }
        Loader { width: parent.width; visible: !!sourceComponent; sourceComponent: panel.game.actions || null }
        GameAction {
            app: panel.app; visible: panel.app.arcade
            available: !panel.app.result
            leadingIcon: panel.game.playing ? "" : ""
            text: (panel.game.playing ? Eitr.I18n.tr("Pause") : panel.app.progress ? Eitr.I18n.tr("Resume") : Eitr.I18n.tr("Start"))+"  P"
            onClicked: panel.game.toggle()
        }
        GameAction {
            app: panel.app
            visible: panel.name!=="mines" && !panel.app.arcade
            text: Eitr.I18n.tr("Undo"); leadingIcon: ""
            available: !!panel.game.canUndo && !panel.app.result
            onClicked: { panel.game.undo(); panel.app.forceActiveFocus() }
        }
        GameAction {
            app: panel.app; visible: panel.duel && !panel.game.gravity
            text: Eitr.I18n.tr("Flip board"); leadingIcon: ""
            onClicked: {
                panel.game.flipped = !panel.game.flipped
                panel.game.cursor = panel.game.total-1-panel.game.cursor
                panel.app.forceActiveFocus()
            }
        }
        GameAction {
            app: panel.app; visible: panel.duel || panel.name==="backgammon"
            text: Eitr.I18n.tr("Resign"); leadingIcon: ""
            available: !!panel.game.boardState && !panel.app.result && !panel.game.unavailable && !panel.game.review
            onClicked: {
                if (panel.duel) panel.game.end((panel.game.computer ? panel.game.human : panel.game.boardState.turn)>0 ? "black" : "white")
                else panel.app.finish("black","lost")
            }
        }
        GameAction {
            app: panel.app; text: Eitr.I18n.tr("New game"); leadingIcon: ""
            onClicked: panel.app.requestChange("",null)
        }
        GameAction {
            app: panel.app; text: Eitr.I18n.tr("How to play"); leadingIcon: ""
            onClicked: { panel.app.rulesOpen = true; panel.app.forceActiveFocus() }
        }
    }
}
