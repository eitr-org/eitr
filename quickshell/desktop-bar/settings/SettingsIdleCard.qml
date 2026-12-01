import ".."
import QtQuick
import QtQuick.Layouts
import Eitr as Eitr
import "../ChoiceLists.js" as ChoiceLists

ControlCard {
    id: card
    required property var context
    property var draft: ({})
    readonly property var actions: [
        {id: "dim", label: Eitr.I18n.tr("Dim display")},
        {id: "lock", label: Eitr.I18n.tr("Lock session")},
        {id: "screenOff", label: Eitr.I18n.tr("Turn off display")},
        {id: "suspend", label: Eitr.I18n.tr("Suspend")}
    ]
    readonly property bool loaded: Object.keys(draft).length === actions.length
    readonly property bool dirty: JSON.stringify(draft) !== JSON.stringify(helper.summary.steps)
    readonly property bool ordered: {
        let previous = 0;
        for (const action of actions) {
            const step = draft[action.id];
            if (!step || !step.enabled) continue;
            if (step.minutes <= previous) return false;
            previous = step.minutes;
        }
        return true;
    }

    function edit(step, changes) {
        draft = Object.assign({}, draft, {[step]: Object.assign({}, draft[step], changes)});
    }

    title: Eitr.I18n.tr("Idle timings")
    foreground: SettingsPalette.foreground
    surface: SettingsPalette.surface
    line: SettingsPalette.line
    gold: SettingsInk.gold
    carved: true

    SettingsTarget { objectName: "setting-lockscreen-idle-timings" }
    SettingsHelper {
        id: helper
        active: card.context.active && card.context.page === "lockscreen"
        live: card.context.live
        script: Eitr.Paths.library("eitr_idle.py")
        schema: ({steps: "object"})
        summary: ({steps: {}})
        onSummaryChanged: card.draft = summary.steps
    }
    Repeater {
        model: card.loaded ? card.actions : []
        RowLayout {
            id: row
            required property var modelData
            readonly property var step: card.draft[modelData.id]
            width: parent.width
            spacing: 12
            ChoiceDropdown {
                Layout.fillWidth: true
                foreground: card.foreground
                background: card.surface
                gold: SettingsPalette.accent
                floatingLabel: row.modelData.label
                helperText: Eitr.I18n.tr("Time since last activity")
                choices: ChoiceLists.idleDurations
                current: String(Math.round(row.step.minutes * 60))
                available: row.step.enabled && !helper.busy
                // A step that is switched off keeps its delay, shown faded.
                opacity: row.step.enabled ? 1 : 0.45
                onChosen: value => card.edit(row.modelData.id, {minutes: Number(value) / 60})
            }
            PanelSwitch {
                Layout.alignment: Qt.AlignTop
                Layout.topMargin: 10
                foreground: card.foreground
                accent: SettingsPalette.accent
                Accessible.name: row.modelData.label
                checked: row.step.enabled
                enabled: !helper.busy
                onToggled: card.edit(row.modelData.id, {enabled: checked})
            }
        }
    }
    SettingsText {
        visible: !card.ordered
        text: Eitr.I18n.tr("Give each enabled step a longer delay than the step before it.")
    }
    SettingsText {
        visible: helper.error !== ""
        text: Eitr.I18n.tr("Could not load or apply idle timings.")
    }
    PanelButton {
        visible: card.loaded
        width: Math.min(parent.width, 170)
        foreground: card.foreground
        text: Eitr.I18n.tr("Apply")
        enabled: card.context.live && card.ordered && !helper.busy && (card.dirty || helper.actionError !== "")
        onClicked: helper.change(["save", JSON.stringify(card.draft)])
    }
}
