import ".."
import QtQuick
import Eitr as Eitr
import "../ChoiceLists.js" as ChoiceLists

Column {
    id: barPage
    required property var context
    readonly property var view: context
    readonly property var styleModel: context.styleState
    readonly property var workspaceHelper: context.workspaceHelper
    function dismiss() { return iconsTabPage.visible && iconsTabPage.dismiss ? iconsTabPage.dismiss() : false; }
    width: parent ? parent.width : 0
    spacing: 18
    TabStrip { foreground: SettingsPalette.foreground; gold: SettingsPalette.gold; carved: true;
        width: parent.width
        visible: view.page === "bar"
        height: visible ? 42 : 0
        choices: [{id: "layout", label: Eitr.I18n.tr("Layout")}, {id: "look", label: Eitr.I18n.tr("Look")}, {id: "icons", label: Eitr.I18n.tr("Icons")}, {id: "behaviour", label: Eitr.I18n.tr("Behaviour")}]
        current: view.tab || "layout"
        onChosen: value => { view.tabRequested(value); view.contentY = 0; }
    }
    ControlCard { surface: SettingsPalette.surface; line: SettingsPalette.line; gold: SettingsInk.gold; carved: true;
        title: Eitr.I18n.tr("Layout")
        foreground: view.foreground
        visible: view.page === "bar" && view.tab === "layout"
        SettingsChoiceSection {
            SettingsTarget { objectName: "setting-bar-layout" }
            text: Eitr.I18n.tr("Layout")
            description: Eitr.I18n.tr((ChoiceLists.barLayouts.find(choice => choice.id === styleModel.layout) || {}).description || "")
            foreground: view.foreground
            PictureChoices { foreground: SettingsPalette.foreground; background: SettingsPalette.background; accent: SettingsPalette.accent; gold: SettingsPalette.gold; raised: SettingsPalette.raised; surface: SettingsPalette.surface; line: SettingsPalette.line; muted: SettingsPalette.muted; carved: true;
                kind: "layout"
                edge: styleModel.barPosition
                appearance: styleModel.appearance
                compact: false
                choices: ChoiceLists.barLayouts
                current: styleModel.layout
                onChosen: value => {
                    if (view.live) {
                        styleModel.settingRequested("layout", value);
                    }
                }
            }
        }
        ControlRow {
            id: edgeStyleRow
            SettingsTarget { objectName: "setting-bar-island-style" }
            // tools/choice-lists.json names the key each layout's edge style lives in.
            readonly property string styleKey: (ChoiceLists.barLayouts.find(choice => choice.id === styleModel.layout) || {}).edgeStyle || ""
            readonly property bool islands: styleKey === "islandStyle"
            visible: styleKey !== ""
            text: islands ? Eitr.I18n.tr("Island style") : Eitr.I18n.tr("Side style")
            description: islands ? Eitr.I18n.tr("Float the islands off the screen edge, or attach them to it.")
                : Eitr.I18n.tr("Meet the screen edge with slopes or straight sides.")
            foreground: view.foreground
            ChoiceSegmented { gold: SettingsInk.gold; background: SettingsInk.background;
                foreground: view.foreground
                choices: edgeStyleRow.islands
                    ? [{id: "floating", label: "Floating"}, {id: "attached", label: "Attached"}]
                    : [{id: "slopes", label: "Slopes"}, {id: "straight", label: "Straight"}]
                current: edgeStyleRow.islands ? (styleModel.bar.islandStyle || "floating") : (styleModel.bar.sideStyle || "slopes")
                onChosen: value => {
                    if (view.live) {
                        styleModel.settingRequested(edgeStyleRow.styleKey, value);
                    }
                }
            }
        }
        SettingsChoiceSection {
            SettingsTarget { objectName: "setting-bar-position" }
            text: Eitr.I18n.tr("Position")
            description: Eitr.I18n.tr("Choose the screen edge for the bar.")
            foreground: view.foreground
            PictureChoices { foreground: SettingsPalette.foreground; background: SettingsPalette.background; accent: SettingsPalette.accent; gold: SettingsPalette.gold; raised: SettingsPalette.raised; surface: SettingsPalette.surface; line: SettingsPalette.line; muted: SettingsPalette.muted; carved: true;
                kind: "position"
                edge: styleModel.barPosition
                appearance: styleModel.appearance
                compact: true
                choices: [
                    {
                        id: "top",
                        label: "Top"
                    },
                    {
                        id: "bottom",
                        label: "Bottom"
                    },
                    {
                        id: "left",
                        label: "Left"
                    },
                    {
                        id: "right",
                        label: "Right"
                    }
                ]
                current: styleModel.barPosition
                onChosen: value => {
                    if (view.live) {
                        styleModel.settingRequested("edge", value);
                    }
                }
            }
        }
        ControlRow {
            SettingsTarget { objectName: "setting-bar-show-on" }
            text: Eitr.I18n.tr("Show on")
            description: Eitr.I18n.tr("Choose which displays show a bar.")
            foreground: view.foreground
            ChoiceSegmented { gold: SettingsInk.gold; background: SettingsInk.background;
                foreground: view.foreground
                choices: [
                    {
                        id: "main",
                        label: "Main Display"
                    },
                    {
                        id: "all",
                        label: "All Displays"
                    }
                ]
                current: styleModel.barScreens
                onChosen: value => {
                    if (view.live) {
                        styleModel.settingRequested("screens", value);
                    }
                }
            }
        }
    }
    ControlCard { surface: SettingsPalette.surface; line: SettingsPalette.line; gold: SettingsInk.gold; carved: true;
        title: Eitr.I18n.tr("Look")
        foreground: view.foreground
        visible: view.page === "bar" && view.tab === "look"
        SettingsChoiceSection {
            SettingsTarget { objectName: "setting-bar-appearance" }
            text: Eitr.I18n.tr("Appearance")
            description: Eitr.I18n.tr((ChoiceLists.barAppearances.find(choice => choice.id === styleModel.appearance) || {}).description || "")
            foreground: view.foreground
            PictureChoices { foreground: SettingsPalette.foreground; background: SettingsPalette.background; accent: SettingsPalette.accent; gold: SettingsPalette.gold; raised: SettingsPalette.raised; surface: SettingsPalette.surface; line: SettingsPalette.line; muted: SettingsPalette.muted; carved: true;
                kind: "appearance"
                edge: styleModel.barPosition
                appearance: styleModel.appearance
                compact: true
                choices: ChoiceLists.barAppearances
                current: styleModel.appearance
                onChosen: value => {
                    if (view.live) {
                        styleModel.settingRequested("appearance", value);
                    }
                }
            }
        }
        ControlRow {
            SettingsTarget { objectName: "setting-bar-blur-strength-shared" }
            text: Eitr.I18n.tr("Blur strength (shared)")
            description: Eitr.I18n.tr("Adjust blur across the desktop.")
            foreground: view.foreground
            ChoiceLevel {
                foreground: view.foreground
                accent: view.accent
                choices: styleModel.terminalAppearanceChoices["blur-strength"] || []
                current: styleModel.terminalAppearance["blur-strength"] || ""
                accessibleName: Eitr.I18n.tr("Blur strength (shared)")
                onChosen: value => styleModel.run(styleModel.terminalWriteRef, ["python3", styleModel.terminalScript, "set", "blur-strength", value])
            }
        }
        ChoiceDropdown {
            SettingsTarget { objectName: "setting-bar-workspace-style" }
            floatingLabel: Eitr.I18n.tr("Workspace style")
            helperText: Eitr.I18n.tr("Choose how workspaces appear in the bar.")
            width: Math.min(parent.width, 460)
            gold: SettingsInk.gold; background: SettingsInk.background;
            foreground: view.foreground
            choices: workspaceHelper.summary.choices || []
            current: styleModel.workspaceStyle
            // Each style shows the first four workspaces as the bar draws them, the first one current.
            preview: Component {
                Row {
                    readonly property var choice: parent ? parent.choice : null
                    readonly property string style: choice ? String(choice.value ?? choice.id ?? choice) : ""
                    spacing: 4
                    Repeater {
                        model: 4
                        WorkspaceMarker {
                            required property int index
                            width: 20; height: 20
                            style: parent.style
                            label: String(index + 1)
                            active: index === 0
                            foreground: view.foreground
                            accent: SettingsInk.gold
                            selectedForeground: SettingsInk.background
                        }
                    }
                }
            }
            onChosen: value => {
                if (view.live) {
                    styleModel.workspaceStyleRequested(value);
                }
            }
        }
        SettingsChoiceSection {
            SettingsTarget { objectName: "setting-bar-media-style" }
            text: Eitr.I18n.tr("Media style")
            description: Eitr.I18n.tr("Choose the shape of the playing indicator.")
            foreground: view.foreground
            PictureChoices { foreground: SettingsPalette.foreground; background: SettingsPalette.background; accent: SettingsPalette.accent; gold: SettingsPalette.gold; raised: SettingsPalette.raised; surface: SettingsPalette.surface; line: SettingsPalette.line; muted: SettingsPalette.muted; carved: true;
                kind: "media"
                edge: styleModel.barPosition
                appearance: styleModel.appearance
                compact: true
                choices: ChoiceLists.mediaStyles
                current: styleModel.mediaStyle
                onChosen: value => {
                    if (view.live) {
                        styleModel.settingRequested("mediaStyle", value);
                    }
                }
            }
        }
        ControlRow {
            SettingsTarget { objectName: "setting-bar-media-size" }
            text: Eitr.I18n.tr("Media width")
            description: Eitr.I18n.tr("Show fewer or more bars at the same height.")
            foreground: view.foreground
            ChoiceSegmented {
                gold: SettingsInk.gold; background: SettingsInk.background
                foreground: view.foreground
                choices: ChoiceLists.mediaSizes
                current: styleModel.mediaSize || "medium"
                onChosen: value => { if (view.live) styleModel.settingRequested("mediaSize", value); }
            }
        }
        ControlRow {
            SettingsTarget { objectName: "setting-bar-clock" }
            text: Eitr.I18n.tr("Clock")
            description: Eitr.I18n.tr("Choose the time format.")
            foreground: view.foreground
            ChoiceSegmented { gold: SettingsInk.gold; background: SettingsInk.background;
                foreground: view.foreground
                choices: [
                    {
                        id: "12h",
                        label: "12-hour"
                    },
                    {
                        id: "24h",
                        label: "24-hour"
                    }
                ]
                current: styleModel.clockFormat
                onChosen: value => {
                    if (view.live) {
                        styleModel.settingRequested("clock", value);
                    }
                }
            }
        }
    }
    ControlCard { surface: SettingsPalette.surface; line: SettingsPalette.line; gold: SettingsInk.gold; carved: true;
        title: Eitr.I18n.tr("Behaviour")
        foreground: view.foreground
        visible: view.page === "bar" && view.tab === "behaviour"
        ToggleRow {
            SettingsTarget { objectName: "setting-bar-auto-hide" }
            text: Eitr.I18n.tr("Auto-hide")
            description: Eitr.I18n.tr("Hide the bar until you reach its screen edge.")
            foreground: view.foreground
            accent: view.accent
            checked: styleModel.barAutoHide
            onToggled: checked => {
                if (view.live) {
                    styleModel.settingRequested("autohide", checked ? "yes" : "no");
                }
            }
        }
        ToggleRow {
            SettingsTarget { objectName: "setting-bar-collapse-icons" }
            text: Eitr.I18n.tr("Collapse icons")
            description: Eitr.I18n.tr("Show a button to hide or reveal status icons in Full, Centered, Tabs and Islands.")
            foreground: view.foreground
            accent: view.accent
            checked: styleModel.barCollapseIcons
            onToggled: checked => {
                if (view.live) styleModel.settingRequested("collapseIcons", checked ? "yes" : "no");
            }
        }
        ToggleRow {
            SettingsTarget { objectName: "setting-bar-moments" }
            text: Eitr.I18n.tr("Bar moments")
            description: Eitr.I18n.tr("Show brief notifications, levels and song changes in the bar.")
            foreground: view.foreground
            accent: view.accent
            checked: styleModel.barMoments !== false
            onToggled: checked => {
                if (view.live) styleModel.settingRequested("moments", checked ? "true" : "false");
            }
        }
        ToggleRow {
            SettingsTarget { objectName: "setting-bar-dock" }
            text: Eitr.I18n.tr("Dock")
            description: Eitr.I18n.tr("Show the application dock.")
            foreground: view.foreground
            accent: view.accent
            visible: !WindowedMode.enabled
            checked: styleModel.barDock
            onToggled: checked => {
                if (view.live) {
                    styleModel.settingRequested("dock", checked ? "yes" : "no");
                }
            }
        }
        ToggleRow {
            SettingsTarget { objectName: "setting-bar-dock-previews" }
            text: Eitr.I18n.tr("Dock previews")
            description: Eitr.I18n.tr("Show live window previews when hovering dock icons. Turn off to show titles only.")
            foreground: view.foreground
            accent: view.accent
            checked: styleModel.barDockPreviews !== false
            onToggled: checked => {
                if (view.live) {
                    styleModel.settingRequested("dockPreviews", checked ? "yes" : "no");
                }
            }
        }
        ToggleRow {
            SettingsTarget { objectName: "setting-bar-reduce-motion" }
            text: Eitr.I18n.tr("Reduce motion")
            description: Eitr.I18n.tr("Minimise decorative movement.")
            foreground: view.foreground
            accent: view.accent
            checked: DesktopStyle.reduceMotion
            onToggled: checked => {
                if (view.live) {
                    styleModel.settingRequested("reduceMotion", checked ? "yes" : "no");
                }
            }
        }
        ToggleRow {
            SettingsTarget { objectName: "setting-bar-lyrics" }
            text: Eitr.I18n.tr("Online lyrics")
            description: Eitr.I18n.tr("Drop looks up song lyrics on LRCLIB, sending each song's title, artist and album.")
            foreground: view.foreground
            accent: view.accent
            checked: styleModel.barLyrics
            onToggled: checked => {
                if (view.live) {
                    styleModel.settingRequested("lyrics", checked ? "yes" : "no");
                }
            }
        }
        ToggleRow {
            SettingsTarget { objectName: "setting-bar-keep-expanded" }
            text: Eitr.I18n.tr("Keep expanded")
            description: Eitr.I18n.tr("Keep the centered bar expanded.")
            foreground: view.foreground
            accent: view.accent
            checked: styleModel.bar.pinned === "yes"
            onToggled: checked => {
                if (view.live) {
                    styleModel.settingRequested("pinned", checked ? "yes" : "no");
                }
            }
        }
    }
    SettingsBarIconsPage {
        id: iconsTabPage
        context: barPage.context
        width: parent.width
        visible: !!barPage.view && barPage.view.page === "bar" && barPage.view.tab === "icons"
    }
}
