import ".."
import QtQuick
import Quickshell
import Quickshell.Io
import Eitr as Eitr
import "../ChoiceLists.js" as ChoiceLists
import "../JsonState.js" as JsonState

// The bar's saved settings and workspace palette: read at start and when their
// files change, written after a short delay, and the bar IPC that edits them.
Scope {
    id: preferences
    property var host
    property var barWindows
    readonly property bool saving: saveBarSettings.running
    Binding { target: PluginRegistry; property: "clockFormat"; value: preferences.host.barClock }
    // Empty-bar double-click cycles follow tools/choice-lists.json (left: appearances, right: layouts).
    function nextAppearance(current) { return ChoiceLists.next(ChoiceLists.barAppearances, current); }
    function nextLayout(current) { return ChoiceLists.next(ChoiceLists.barLayouts, current); }
    function updateBarSetting(key, value) {
        if (key === "iconOrder") {
            host.barIconOrderJson = (value === "reset" || value === "null" || value === "") ? "" : String(value);
            return;
        }
        var choices = {appearance: ChoiceLists.ids(ChoiceLists.barAppearances), layout: ChoiceLists.ids(ChoiceLists.barLayouts), edge: ["top", "bottom", "left", "right"], pinned: ["yes", "no"], screens: ["main", "all"], autohide: ["yes", "no"], dock: ["yes", "no"], dockPreviews: ["yes", "no"], collapseIcons: ["yes", "no"], reduceMotion: ["yes", "no"], mediaStyle: ChoiceLists.ids(ChoiceLists.mediaStyles), mediaSize: ChoiceLists.ids(ChoiceLists.mediaSizes), clock: ["12h", "24h"], lyrics: ["yes", "no"], moments: ["true", "false"], islandStyle: ["floating", "attached"], sideStyle: ["slopes", "straight"]};
        if (!choices[key] || choices[key].indexOf(value) === -1) return;
        if (key === "appearance") host.barAppearance = value;
        else if (key === "layout") host.barLayout = value;
        else if (key === "pinned") host.barPinned = value === "yes";
        else if (key === "mediaStyle") host.barMediaStyle = value;
        else if (key === "mediaSize") host.barMediaSize = value;
        else if (key === "clock") host.barClock = value;
        else if (key === "moments") host.barMoments = value === "true";
        else if (key === "lyrics") host.barLyrics = value === "yes";
        else if (key === "islandStyle") host.barIslandStyle = value;
        else if (key === "sideStyle") host.barSideStyle = value;
        else if (key === "screens") host.barScreens = value;
        else if (key === "reduceMotion") DesktopStyle.reduceMotion = value === "yes";
        else if (key === "dock") host.barDock = value === "yes";
        else if (key === "collapseIcons") host.barCollapseIcons = value === "yes";
        else if (key === "dockPreviews") host.barDockPreviews = value === "yes";
        else if (key === "autohide") host.barAutoHide = value === "yes";
        else host.barEdge = value;
        host.settingsDirty = true;
        settingsSaveDelay.restart();
    }

    IpcHandler {
        target: "bar"
        function reload(): void { preferences.host.requestBarReload(); }
        function idleLock(enabled: bool): void { host.idleLockEnabled = enabled; }
        function workspaces(): string { return JSON.stringify({count: host.workspaceCount, limit: DesktopStyle.workspaceCount}); }
        function status(): string {
            const bars = preferences.barWindows.instances.map(window => {
                const status = host.verticalBar ? window.verticalEnd : window.rightSide;
                const zone = status.rightZone;
                const toggle = host.verticalBar ? status.statusToggleItem : window.statusToggle;
                return {
                    screen: window.screen.name,
                    rightItemIds: (zone ? zone.items : BarIconOrder.zoneItems("right")).map(item => item.id),
                    hasHideable: zone ? zone.hasHideable : null,
                    toggleVisible: !!(toggle && toggle.visible),
                    toggleWidth: toggle ? toggle.width : 0
                };
            });
            return JSON.stringify({
                layout: host.barLayout, edge: host.barEdge, verticalBar: host.verticalBar,
                centeredLayout: host.centeredLayout, notchLayout: host.notchLayout,
                dynamicLayout: host.dynamicLayout, dropLayout: host.dropLayout, islandsLayout: host.islandsLayout,
                focus: FocusMode.enabled, barVisible: host.barVisible, statusOpen: host.statusOpen,
                collapseIcons: host.barCollapseIcons ? "yes" : "no", iconsOpen: host.iconsOpen, bars: bars
            });
        }
        function visibility(): void { host.barVisible = !host.barVisible; }
        function update(key: string, value: string): void { preferences.updateBarSetting(key, value) }
        function toggle(kind: string): void {
            if (kind === "appearance") preferences.updateBarSetting(kind, preferences.nextAppearance(host.barAppearance));
            else if (kind === "layout") preferences.updateBarSetting(kind, preferences.nextLayout(host.barLayout));
            // A bar hidden from the Control Center comes back first; otherwise auto-hide switches.
            else if (kind === "autohide") {
                if (!host.barVisible) host.barVisible = true;
                else preferences.updateBarSetting(kind, host.barAutoHide ? "no" : "yes");
            }
        }
    }

    FileView {
        id: settingsSchema
        path: Quickshell.shellDir + "/login-settings.json"
        blockLoading: true
    }
    function loadBarSettings() {
        if (host.settingsDirty || saveBarSettings.running) return;
        const parsed = JsonState.parse(barSettingsFile.text(), 0, {});
        const definition = JSON.parse(settingsSchema.text())["bar-settings.py"];
        const data = parsed.ok ? parsed.data : {};
        if (data.layout === "split") data.layout = "centered";
        const settings = {};
        for (const key of Object.keys(definition.defaults))
            settings[key] = definition.options[key].indexOf(data[key]) >= 0 ? data[key] : definition.defaults[key];
                host.barAppearance = settings.appearance;
                host.barLayout = ChoiceLists.ids(ChoiceLists.barLayouts).indexOf(settings.layout) >= 0 ? settings.layout : ChoiceLists.barLayouts[0].id;
                host.barEdge = settings.edge;
                host.barPinned = settings.pinned === "yes";
                host.barMediaStyle = settings.mediaStyle;
                host.barMediaSize = settings.mediaSize;
                host.barClock = settings.clock === "24h" ? "24h" : "12h";
                host.barMoments = settings.moments;
                host.barLyrics = settings.lyrics === "yes";
                host.barIslandStyle = settings.islandStyle === "attached" ? "attached" : "floating";
                host.barSideStyle = settings.sideStyle === "straight" ? "straight" : "slopes";
                host.barScreens = settings.screens || "main";
                host.barAutoHide = settings.autohide === "yes";
                host.barDock = settings.dock !== "no";
                host.barCollapseIcons = settings.collapseIcons === "yes";
                host.barDockPreviews = settings.dockPreviews !== "no";
                DesktopStyle.reduceMotion = settings.reduceMotion === "yes";
                host.barIconOrderJson = data.iconOrder && typeof data.iconOrder === "object" ? JSON.stringify(data.iconOrder) : "";
    }
    FileView {
        id: barSettingsFile
        path: Eitr.Paths.config("quickshell/desktop-bar/bar-settings.json")
        blockLoading: true
        onLoaded: preferences.loadBarSettings()
        onLoadFailed: preferences.loadBarSettings()
    }

    PreferenceWatch {
        path: Eitr.Paths.config("quickshell/desktop-bar/bar-settings.json")
        onChanged: settingsReload.restart()
    }
    Timer {
        id: settingsReload
        interval: 40
        onTriggered: {
            if (saveBarSettings.running || host.settingsDirty) restart();
            else barSettingsFile.reload();
        }
    }

    Timer {
        id: settingsSaveDelay
        interval: 100
        onTriggered: preferences.persistBarSettings()
    }

    function persistBarSettings() {
        if (saveBarSettings.running) return;
        host.settingsDirty = false;
        saveBarSettings.command = ["python3", Quickshell.shellDir + "/scripts/bar-settings.py",
            "set-json", JSON.stringify({
                appearance: host.barAppearance,
                layout: host.barLayout,
                edge: host.barEdge,
                pinned: host.barPinned ? "yes" : "no",
                screens: host.barScreens,
                autohide: host.barAutoHide ? "yes" : "no",
                reduceMotion: DesktopStyle.reduceMotion ? "yes" : "no",
                mediaStyle: host.barMediaStyle,
                mediaSize: host.barMediaSize,
                dock: host.barDock ? "yes" : "no",
                dockPreviews: host.barDockPreviews ? "yes" : "no",
                clock: host.barClock,
                moments: host.barMoments,
                collapseIcons: host.barCollapseIcons ? "yes" : "no",
                lyrics: host.barLyrics ? "yes" : "no",
                islandStyle: host.barIslandStyle,
                sideStyle: host.barSideStyle
            })];
        saveBarSettings.running = true;
    }

    Process {
        id: saveBarSettings
        onExited: {
            if (host.settingsDirty) preferences.persistBarSettings();
            else barSettingsFile.reload();
        }
    }

    function setWorkspaceStyle(style) {
        host.workspaceStyle = style;
        saveWorkspaceStyle.command = ["python3", Quickshell.shellDir + "/scripts/workspace-style.py", style];
        saveWorkspaceStyle.running = true;
    }

    Process {
        id: saveWorkspaceStyle
        onExited: if (!workspacePalette.running) workspacePalette.running = true
    }

    Process {
        id: workspacePalette
        command: ["python3", Quickshell.shellDir + "/scripts/workspace-color.py"]
        running: true
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var palette = JSON.parse(text);
                    PluginRegistry.palette = palette.palette || ({});
                    host.themeActiveBg = palette.background;
                    host.themeActiveFg = palette.foreground;
                    if (!saveWorkspaceStyle.running) host.workspaceStyle = palette.style;
                    host.themeMenuBg = palette.menuBackground;
                    host.themeMenuFg = palette.menuForeground;
                    host.themeFg = palette.menuForeground;
                    DesktopStyle.criticalColor = palette.critical;
                    DesktopStyle.warningColor = (palette.palette || {}).color3 || "#e5a03c";
                } catch (e) {}
            }
        }
    }

    PreferenceWatch {
        path: Eitr.Paths.config("theme/current/colors.toml")
        ancestor: Eitr.Paths.config("theme")
        onChanged: paletteReload.restart()
    }
    PreferenceWatch {
        path: Eitr.Paths.config("quickshell/desktop-bar/workspace-style.json")
        onChanged: paletteReload.restart()
    }
    Timer {
        id: paletteReload
        interval: 40
        onTriggered: {
            if (workspacePalette.running || saveWorkspaceStyle.running) restart();
            else workspacePalette.running = true;
        }
    }
}
