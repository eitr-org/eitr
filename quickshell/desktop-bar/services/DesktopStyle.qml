pragma Singleton
import ".."
import QtQuick
import Eitr as Eitr
import Quickshell
import Quickshell.Io
import "../ChoiceLists.js" as ChoiceLists

// Shared motion policy, corners, window gaps/layout and critical-notification color.
// desktop-style.py reloads the saved preferences; theme refresh supplies criticalColor.
QtObject {
    id: style
    property var styles: ({})
    property string defaultStyle: "rounded"
    property var windowLayout: ({layout: "dwindle", scrollDirection: "right", scrollWidth: "half", scrollFocusFit: "fit", scrollFollowFocus: "yes", scrollFullscreen: "yes"})
    function selectLayout(key, value) {
        if (save.running) return;
        save.command = ["python3", Quickshell.shellDir + "/scripts/desktop-style.py", "set", key, value];
        save.running = true;
    }
    function applyLayout(preference) {
        const defaults = {layout: "dwindle", scrollDirection: "right", scrollWidth: "half", scrollFocusFit: "fit", scrollFollowFocus: "yes", scrollFullscreen: "yes"};
        const choices = {layout: ChoiceLists.windowLayouts.filter(choice => choice.id !== "windowed"), scrollDirection: ChoiceLists.scrollingDirections, scrollWidth: ChoiceLists.scrollingWidths, scrollFocusFit: ChoiceLists.scrollingFocusFit};
        for (const key of Object.keys(defaults)) {
            const options = choices[key] ? ChoiceLists.ids(choices[key]) : ["yes", "no"];
            if (options.includes(preference[key])) defaults[key] = preference[key];
        }
        windowLayout = defaults;
        workspaceMode = preference.workspaceMode === "split" ? "split" : "shared";
        workspaceCount = Number.isInteger(preference.workspaceCount) && preference.workspaceCount >= 5 && preference.workspaceCount <= 10 ? preference.workspaceCount : 10;
        workspaceAlwaysShow = Number.isInteger(preference.workspaceAlwaysShow) && preference.workspaceAlwaysShow >= 2 && preference.workspaceAlwaysShow <= workspaceCount ? preference.workspaceAlwaysShow : 5;
    }
    property string workspaceMode: "shared"
    property int workspaceCount: 10
    property int workspaceAlwaysShow: 5
    function selectWorkspace(key, value) {
        if (save.running) return;
        save.command = ["python3", Quickshell.shellDir + "/scripts/desktop-style.py", "set", key, String(value)];
        save.running = true;
    }
    property string gaps: "default"
    function selectGaps(value) {
        if (save.running || !ChoiceLists.ids(ChoiceLists.windowGaps).includes(value)) return;
        save.command = ["python3", Quickshell.shellDir + "/scripts/desktop-style.py", "set", "gaps", value];
        save.running = true;
    }
    property string corners: defaultStyle
    property color criticalColor: "#e05c68"
    // The theme's yellow (color3): high but not yet critical, such as a busy CPU.
    property color warningColor: "#e5a03c"
    // Usage levels shared by gauges: the caller's colour below 75%, warning from 75%, critical from 90%.
    function usageColor(usage, normal) {
        return usage === null || usage === undefined || usage < 75 ? normal : usage < 90 ? warningColor : criticalColor;
    }
    property string preferenceText: ""
    readonly property var options: Object.keys(styles).map(key => ({key: key, label: styles[key].label}))
    readonly property real scale: styles[corners] ? styles[corners].scale : 1

    property bool reduceMotion: false
    // Set by the bar: the Website appearance (site palette and gold labels).
    property bool website: false
    function motionDuration(milliseconds) { return reduceMotion || FocusMode.enabled ? 0 : milliseconds; }

    function radius(value) { return value * scale; }
    function select(value) {
        if (save.running || !styles[value]) return;
        corners = value;
        save.command = ["python3", Quickshell.shellDir + "/scripts/desktop-style.py", "set", value];
        save.running = true;
    }
    function apply(text) {
        try {
            const preference = JSON.parse(text);
            applyLayout(preference);
            gaps = ChoiceLists.ids(ChoiceLists.windowGaps).includes(preference.gaps) ? preference.gaps : "default";
            let value = preference.corners;
            corners = styles[value] ? value : defaultStyle;
        } catch (error) { applyLayout({}); corners = defaultStyle; gaps = "default"; }
    }

    property Process save: Process {}
    property FileView definitions: FileView {
        path: Quickshell.shellDir + "/corner-styles.json"
        printErrors: false
        onLoaded: {
            try {
                let data = JSON.parse(text());
                style.styles = data.styles;
                style.defaultStyle = data.default;
                style.apply(style.preferenceText);
            } catch (error) { console.warn("Invalid corner-styles.json:", error); }
        }
    }
    property FileView preference: FileView {
        path: Eitr.Paths.config("eitr/style.json")
        watchChanges: true; printErrors: false
        onFileChanged: reload()
        onLoaded: {
            try {
                Eitr.Paths.settings(text());
                style.preferenceText = text();
                style.apply(style.preferenceText);
            } catch (error) { console.warn("Invalid corner settings:", error); }
        }
        onLoadFailed: { style.applyLayout({}); style.preferenceText = ""; style.corners = style.defaultStyle; style.gaps = "default"; }
    }
    property IpcHandler ipc: IpcHandler {
        target: "style"
        function reload(): void { style.preference.reload(); }
    }
}
