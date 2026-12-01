import ".."
import QtQuick
import Quickshell
import Eitr as Eitr

Column {
    required property var context
    readonly property var view: context
    readonly property var styleModel: context.styleState
    width: parent ? parent.width : 0
    spacing: 18
    ControlCard { surface: SettingsPalette.surface; line: SettingsPalette.line; gold: SettingsInk.gold; carved: true;
        title: Eitr.I18n.tr("Lockscreen")
        foreground: view.foreground
        visible: view.page === "lockscreen"
        SettingsChoiceSection {
            SettingsTarget { objectName: "setting-lockscreen-design" }
            text: Eitr.I18n.tr("Design")
            description: Eitr.I18n.tr("Choose the appearance of the locked screen.")
            foreground: view.foreground
            PictureChoices { foreground: SettingsPalette.foreground; background: SettingsPalette.background; accent: SettingsPalette.accent; gold: SettingsPalette.gold; raised: SettingsPalette.raised; surface: SettingsPalette.surface; line: SettingsPalette.line; muted: SettingsPalette.muted; carved: true;
                kind: "lockscreen"
                edge: styleModel.barPosition
                appearance: styleModel.appearance
                compact: false
                choices: styleModel.lockscreens
                current: styleModel.lockscreen
                previewable: true
                // Shows the design full screen without locking; Escape closes it.
                onPreviewRequested: value => {
                    if (view.live) Quickshell.execDetached(["bash", Eitr.Paths.code("quickshell/lockscreen/scripts/launch.sh"), "preview", value]);
                }
                onChosen: value => {
                    if (view.live) {
                        styleModel.run(styleModel.lockscreenWriteRef, ["python3", styleModel.lockscreenScript, "select", value]);
                    }
                }
            }
        }
        ToggleRow {
            SettingsTarget { objectName: "setting-lockscreen-idle-lock" }
            SettingsTarget { objectName: "setting-lockscreen-idle-timings" }
            text: Eitr.I18n.tr("Idle Lock")
            description: Eitr.I18n.tr("Run the enabled idle steps automatically.")
            foreground: view.foreground
            accent: view.accent
            checked: view.idleEnabled
            editable: true
            tooltipBackground: view.background
            onEditRequested: idleTimings.open()
            onToggled: checked => {
                if (view.live) {
                    view.idleToggleRequested();
                }
            }
        }
    }
    SettingsIdleSheet { id: idleTimings; context: view }
}
