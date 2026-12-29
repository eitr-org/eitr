import ".."
import QtQuick
import Quickshell.Io
import Eitr as Eitr
import "../PanelStyle.js" as PanelStyle

Column {
    id: page
    required property var context
    width: parent ? parent.width : 0
    spacing: 18
    property var assigned: []
    readonly property var numbers: {
        const values = assigned.length ? assigned.slice() :
            Array.from({length: DesktopStyle.workspaceCount}, (unused, index) => index + 1);
        for (const number of WindowedMode.exceptions)
            if (!values.includes(number)) values.push(number);
        return values.sort((first, second) => first - second);
    }
    FileView {
        path: Eitr.Paths.state("eitr/workspaces.json")
        printErrors: false; watchChanges: true
        onFileChanged: reload()
        onLoaded: {
            try { page.assigned = Eitr.Paths.settings(text()).rows.map(row => row.id); }
            catch (error) { page.assigned = []; }
        }
    }
    ControlCard {
        surface: SettingsPalette.surface; line: SettingsPalette.line; gold: SettingsInk.gold; carved: true
        title: Eitr.I18n.tr("Windowed")
        foreground: page.context.foreground
        ToggleRow {
            SettingsTarget { objectName: "setting-windowed-desktop" }
            text: Eitr.I18n.tr("Whole desktop")
            description: Eitr.I18n.tr("Set all workspaces at once, then adjust individual ones below.")
            foreground: page.context.foreground; accent: page.context.accent
            checked: WindowedMode.desktop
            available: !WindowedMode.busy
            onToggled: checked => { if (page.context.live) WindowedMode.apply([checked ? "on" : "off", "--desktop"]); }
        }
        Column {
            width: parent.width; spacing: 8
            SettingsTarget { objectName: "setting-windowed-workspaces" }
            Text {
                text: Eitr.I18n.tr("Workspaces")
                color: page.context.foreground
                font.family: DesktopFonts.family; font.pixelSize: PanelStyle.bodySize
            }
            Flow {
                width: parent.width; spacing: 6
                Repeater {
                    model: page.numbers
                    PanelButton {
                        required property int modelData
                        width: 42
                        text: String(modelData)
                        foreground: page.context.foreground
                        selected: WindowedMode.selected(modelData)
                        available: !WindowedMode.busy
                        Accessible.checkable: true
                        Accessible.checked: selected
                        onClicked: if (page.context.live) WindowedMode.apply(["toggle", "--workspace", text])
                    }
                }
            }
        }
    }
    ControlCard {
        surface: SettingsPalette.surface; line: SettingsPalette.line; gold: SettingsInk.gold; carved: true
        title: Eitr.I18n.tr("Title bars and dock")
        foreground: page.context.foreground
        ChoiceDropdown {
            SettingsTarget { objectName: "setting-windowed-buttons" }
            width: parent.width
            floatingLabel: Eitr.I18n.tr("Title bar buttons")
            helperText: Eitr.I18n.tr("Close, minimize, maximize and tile, starting at the outer edge.")
            foreground: page.context.foreground; gold: SettingsInk.gold; background: SettingsInk.background
            choices: [{id: "mac", label: Eitr.I18n.tr("Mac (left)")}, {id: "windows", label: Eitr.I18n.tr("Windows (right)")}]
            current: WindowedMode.buttons
            enabled: !WindowedMode.busy
            onChosen: value => { if (page.context.live) WindowedMode.apply(["buttons", value]); }
        }
        ToggleRow {
            SettingsTarget { objectName: "setting-windowed-autohide" }
            text: Eitr.I18n.tr("Auto-hide dock")
            description: Eitr.I18n.tr("Reveal the dock at the opposite edge without changing the bar.")
            foreground: page.context.foreground; accent: page.context.accent
            checked: WindowedMode.saved.autoHide === true
            available: !WindowedMode.busy
            onToggled: checked => { if (page.context.live) WindowedMode.apply(["autohide", checked ? "on" : "off"]); }
        }
    }
    Text {
        width: parent.width; wrapMode: Text.WordWrap
        color: page.context.foreground
        font.family: DesktopFonts.family; font.pixelSize: PanelStyle.bodySize
        visible: text !== ""
        text: WindowedMode.error
    }
}
