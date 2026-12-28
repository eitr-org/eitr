pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls.Basic
import Quickshell.Io
import Eitr as Eitr
import "../desktop-bar/PanelStyle.js" as Style

Rectangle {
    id: dialog
    required property var app
    color: Qt.alpha("black",0.46)
    MouseArea { anchors.fill: parent }
    FileView {
        path: Eitr.Paths.code("quickshell/games/rules.json")
        onLoaded: dialog.rules = JSON.parse(text())
    }
    property var rules: ({})
    readonly property var sections: rules[app.gameId]?.sections || {}
    function scrollRules(key) {
        const amount = key===Qt.Key_Up ? -40 : key===Qt.Key_Down ? 40 :
            key===Qt.Key_PageUp ? -scroll.height : key===Qt.Key_PageDown ? scroll.height : 0
        scroll.contentY = Math.max(0,Math.min(scroll.contentY+amount,scroll.contentHeight-scroll.height))
    }
    onVisibleChanged: if (visible) scroll.contentY = 0
    Rectangle {
        anchors.centerIn: parent
        width: Math.min(dialog.width-48,dialog.app.rulesOpen ? 640 : 460)
        height: Math.min(dialog.height-48,content.height+footer.height+66)
        color: dialog.app.background
        radius: dialog.app.radius
        border.color: dialog.app.accent
        Flickable {
            id: scroll
            anchors { left: parent.left; right: parent.right; top: parent.top; bottom: footer.top; margins: 22 }
            contentHeight: content.height
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { policy: scroll.contentHeight>scroll.height ? ScrollBar.AsNeeded : ScrollBar.AlwaysOff }
            Column {
                id: content
                width: scroll.width-10
                spacing: 14
                GameLabel {
                    app: dialog.app
                    font.bold: true; font.pixelSize: Style.headingSize
                    width: parent.width; wrapMode: Text.Wrap
                    text: dialog.app.rulesOpen ? dialog.app.names[dialog.app.page] :
                        Eitr.I18n.tr("Start a new game?")
                }
                GameLabel {
                    app: dialog.app; visible: !dialog.app.rulesOpen
                    width: parent.width; wrapMode: Text.Wrap
                    text: Eitr.I18n.tr("Your current game will be lost.")
                }
                Repeater {
                    model: dialog.app.rulesOpen ? Object.keys(dialog.sections) : []
                    Column {
                        required property string modelData
                        width: content.width
                        spacing: 3
                        GameLabel {
                            app: dialog.app; font.bold: true; color: dialog.app.accent
                            text: Eitr.I18n.tr(parent.modelData)
                        }
                        GameLabel {
                            app: dialog.app; width: parent.width; wrapMode: Text.Wrap
                            text: Eitr.I18n.tr(dialog.sections[parent.modelData] || "")
                        }
                    }
                }
            }
        }
        Row {
            id: footer
            anchors { bottom: parent.bottom; right: parent.right; margins: 22 }
            spacing: 10
            GameButton {
                app: dialog.app
                text: dialog.app.rulesOpen ? Eitr.I18n.tr("Close") : Eitr.I18n.tr("Cancel")
                leadingIcon: ""; shortcut: "Esc"
                onClicked: dialog.app.dismiss()
            }
            GameButton {
                app: dialog.app; visible: !dialog.app.rulesOpen
                text: Eitr.I18n.tr("New game"); selected: true
                leadingIcon: ""; shortcut: "Enter"
                onClicked: dialog.app.confirmChange()
            }
        }
    }
}
