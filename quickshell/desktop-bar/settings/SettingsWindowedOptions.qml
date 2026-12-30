import ".."
import QtQuick
import Quickshell.Io
import Eitr as Eitr
import "../PanelStyle.js" as PanelStyle

Column {
    id: page
    required property var context
    width: parent ? parent.width : 0
    spacing: 12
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
    Column {
        width: parent.width; spacing: 8
        SettingsTarget { objectName: "setting-windows-windowed-workspaces" }
        Text {
            text: Eitr.I18n.tr("Keep these workspaces tiled")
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
                    selected: !WindowedMode.selected(modelData)
                    // A kept workspace shows an accent border; focus after a click adds no fill,
                    // so unselecting one clears its background at once.
                    focusFill: false
                    outlined: selected
                    border.color: page.context.accent
                    available: !WindowedMode.busy
                    Accessible.checkable: true
                    Accessible.checked: selected
                    onClicked: if (page.context.live) WindowedMode.apply(["toggle", "--workspace", text])
                }
            }
        }
    }
    ChoiceDropdown {
        SettingsTarget { objectName: "setting-windows-windowed-buttons" }
        width: parent.width
        floatingLabel: Eitr.I18n.tr("Title bar buttons")
        helperText: Eitr.I18n.tr("Close, minimize and maximize, starting at the outer edge.")
        foreground: page.context.foreground; gold: SettingsInk.gold; background: SettingsInk.background
        choices: [{id: "mac", label: Eitr.I18n.tr("Mac (left)")}, {id: "windows", label: Eitr.I18n.tr("Windows (right)")}]
        current: WindowedMode.buttons
        enabled: !WindowedMode.busy
        onChosen: value => { if (page.context.live) WindowedMode.apply(["buttons", value]); }
    }
    ToggleRow {
        SettingsTarget { objectName: "setting-windows-windowed-autohide" }
        text: Eitr.I18n.tr("Auto-hide dock")
        description: Eitr.I18n.tr("Reveal the dock at the opposite edge without changing the bar.")
        foreground: page.context.foreground; accent: page.context.accent
        checked: WindowedMode.saved.autoHide === true
        available: !WindowedMode.busy
        onToggled: checked => { if (page.context.live) WindowedMode.apply(["autohide", checked ? "on" : "off"]); }
    }
    ToggleRow {
        SettingsTarget { objectName: "setting-windows-windowed-snap" }
        text: Eitr.I18n.tr("Snap windows")
        description: Eitr.I18n.tr("Drag to an edge or corner")
        foreground: page.context.foreground; accent: page.context.accent
        checked: WindowedMode.saved.snap !== false
        available: !WindowedMode.busy
        onToggled: checked => { if (page.context.live) WindowedMode.apply(["snap", checked ? "on" : "off"]); }
    }
    ToggleRow {
        SettingsTarget { objectName: "setting-windows-windowed-snaplayouts" }
        text: Eitr.I18n.tr("Show snap layouts when dragging to the top")
        description: Eitr.I18n.tr("Drop on a zone to set the window size and position.")
        foreground: page.context.foreground; accent: page.context.accent
        checked: WindowedMode.saved.snapLayouts !== false
        available: !WindowedMode.busy && WindowedMode.saved.snap !== false
        onToggled: checked => { if (page.context.live) WindowedMode.apply(["snapLayouts", checked ? "on" : "off"]); }
    }
    ToggleRow {
        SettingsTarget { objectName: "setting-windows-windowed-snapassist" }
        text: Eitr.I18n.tr("Suggest windows to fill the free space")
        description: Eitr.I18n.tr("Pick a window for each open zone, or press Esc to stop.")
        foreground: page.context.foreground; accent: page.context.accent
        checked: WindowedMode.saved.snapAssist !== false
        available: !WindowedMode.busy
        onToggled: checked => { if (page.context.live) WindowedMode.apply(["snapAssist", checked ? "on" : "off"]); }
    }
}
