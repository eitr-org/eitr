import ".."
import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import Eitr as Eitr
import "../ChoiceLists.js" as ChoiceLists
import "../PanelStyle.js" as PanelStyle

// Idle timings in a small popup opened from the Idle Lock row. Each change saves itself
// once the enabled steps are in order; an out-of-order draft is shown, not saved.
Popup {
    id: sheet
    required property var context
    property var draft: ({})
    property int draftRevision: 0
    property int syncedRevision: 0
    property int savingRevision: -1
    readonly property var actions: [
        {id: "dim", label: Eitr.I18n.tr("Dim display"), help: Eitr.I18n.tr("Lowers the screen brightness.")},
        {id: "lock", label: Eitr.I18n.tr("Lock session"), help: Eitr.I18n.tr("Shows the lockscreen.")},
        {id: "screenOff", label: Eitr.I18n.tr("Turn off display"), help: Eitr.I18n.tr("Blanks the screens.")},
        {id: "suspend", label: Eitr.I18n.tr("Suspend"), help: Eitr.I18n.tr("Puts the computer to sleep.")}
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
        draftRevision += 1;
        draft = Object.assign({}, draft, {[step]: Object.assign({}, draft[step], changes)});
        if (ordered) saveDelay.restart();
    }
    function save() {
        if (!context.live || !ordered) return;
        if (!dirty) {
            if (savingRevision < 0) syncedRevision = draftRevision;
            return;
        }
        if (helper.busy) { saveDelay.restart(); return; }
        savingRevision = draftRevision;
        helper.change(["save", JSON.stringify(draft)]);
    }
    function applySummary(steps) {
        if (savingRevision < 0 && draftRevision === syncedRevision) {
            draft = steps;
            return;
        }
        if (savingRevision < 0 && helper.actionError === "" && ordered && dirty) {
            saveDelay.stop();
            save();
        }
    }

    parent: Overlay.overlay
    anchors.centerIn: parent
    width: Math.min(440, parent ? parent.width - 40 : 440)
    padding: 24
    modal: true
    dim: true
    focus: true
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
    Overlay.modal: Rectangle { color: Qt.alpha("black", 0.45) }
    background: Rectangle {
        radius: DesktopStyle.radius(12)
        color: Qt.rgba(SettingsPalette.surface.r, SettingsPalette.surface.g, SettingsPalette.surface.b, 1)
        border.width: 1
        border.color: Qt.alpha(SettingsInk.gold, 0.4)
    }
    onClosed: {
        saveDelay.stop();
        if (ordered) save();
        else {
            draft = helper.summary.steps;
            syncedRevision = draftRevision;
        }
    }

    SettingsHelper {
        id: helper
        active: sheet.context.active && sheet.context.page === "lockscreen"
        live: sheet.context.live
        script: Eitr.Paths.library("eitr_idle.py")
        schema: ({steps: "object"})
        summary: ({steps: {}})
        onSaved: {
            if (sheet.savingRevision >= 0) {
                sheet.syncedRevision = Math.max(sheet.syncedRevision, sheet.savingRevision);
                sheet.savingRevision = -1;
            }
            if (sheet.draftRevision > sheet.syncedRevision && sheet.ordered && sheet.dirty) {
                saveDelay.stop();
                Qt.callLater(sheet.save);
            }
        }
        onActionErrorChanged: {
            if (actionError !== "") sheet.savingRevision = -1;
        }
        onSummaryChanged: sheet.applySummary(summary.steps)
    }
    Timer { id: saveDelay; interval: 400; onTriggered: sheet.save() }

    contentItem: Column {
        spacing: 14
        Text {
            width: parent.width
            text: Eitr.I18n.tr("Idle timings")
            color: SettingsPalette.foreground
            font.family: SiteStyle.carved
            font.pixelSize: PanelStyle.headingSize
        }
        SettingsText {
            width: parent.width
            wrapMode: Text.WordWrap
            text: Eitr.I18n.tr("Each delay counts from your last activity. Changes save automatically.")
        }
        Repeater {
            model: sheet.loaded ? sheet.actions : []
            Item {
                id: row
                required property var modelData
                readonly property var step: sheet.draft[modelData.id]
                width: parent.width
                height: field.height
                ChoiceDropdown {
                    id: field
                    width: parent.width - toggle.width - 12
                    foreground: SettingsPalette.foreground
                    background: SettingsPalette.surface
                    gold: SettingsPalette.accent
                    floatingLabel: row.modelData.label
                    helperText: row.modelData.help
                    choices: ChoiceLists.idleDurations
                    current: String(Math.round(row.step.minutes * 60))
                    available: row.step.enabled
                    // A step that is switched off keeps its delay, shown faded.
                    opacity: row.step.enabled ? 1 : 0.45
                    onChosen: value => sheet.edit(row.modelData.id, {minutes: Number(value) / 60})
                }
                PanelSwitch {
                    id: toggle
                    anchors.right: parent.right
                    y: field.fieldCenter - height / 2
                    foreground: SettingsPalette.foreground
                    accent: SettingsPalette.accent
                    Accessible.name: row.modelData.label
                    checked: row.step.enabled
                    onToggled: sheet.edit(row.modelData.id, {enabled: checked})
                }
            }
        }
        SettingsText {
            width: parent.width
            wrapMode: Text.WordWrap
            visible: !sheet.ordered
            text: Eitr.I18n.tr("Give each enabled step a longer delay than the step before it.")
        }
        SettingsText {
            width: parent.width
            wrapMode: Text.WordWrap
            visible: helper.error !== "" || helper.actionError !== ""
            text: Eitr.I18n.tr("Could not load or apply idle timings.")
        }
        PanelButton {
            anchors.right: parent.right
            width: 110
            foreground: SettingsPalette.foreground
            text: Eitr.I18n.tr("Done")
            onClicked: sheet.close()
        }
    }
}
