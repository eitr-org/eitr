//@ pragma AppId eitr-catalog
import "bar/AppearancePlacement.js" as AppearancePlacement
import QtQuick
import "DockModel.js" as DockModel
import Eitr as Eitr
import Quickshell
import Quickshell.Hyprland
import Quickshell.Io
import "WorkspaceModel.js" as WorkspaceModel
ShellRoot {
    Component.onCompleted: {
        Quickshell.watchFiles = Quickshell.env("EITR_LIVE_RELOAD") === "1";
        PluginRegistry.startDiagnostics();
        shell.recordActiveWindow(Hyprland.activeToplevel);
    }
    id: shell
    signal handbookOpened()
    property string lastActiveWindowAddress: ""
    function recordActiveWindow(toplevel) {
        if (!toplevel) return;
        var addr = String(toplevel.address || "").trim();
        if (addr && !addr.startsWith("0x")) addr = "0x" + addr;
        if (/^0x[0-9a-fA-F]+$/.test(addr)) lastActiveWindowAddress = addr;
    }
    Connections {
        target: Hyprland
        function onActiveToplevelChanged() { shell.recordActiveWindow(Hyprland.activeToplevel); }
        function onRawEvent(event) {
            if (event && event.name === "activewindowv2" && event.data) {
                var addr = String(event.data).trim();
                if (addr && !addr.startsWith("0x")) addr = "0x" + addr;
                if (/^0x[0-9a-fA-F]+$/.test(addr)) shell.lastActiveWindowAddress = addr;
            }
        }
    }
    NetworkService { id: networkOwner }
    NotificationService { id: notificationsService; transientSuppress: cleanOverlay.active }
    RemoteAccessService { id: remoteAccessService; observing: shell.remotePanelsOpen }
    WelcomeSession { id: welcome; host: shell; networkSummary: networkOwner.summary }
    BarReload {
        id: barReload
        versionPath: Quickshell.env("EITR_LIVE_RELOAD") === "0" ? Quickshell.shellDir + "/../../version" : ""
        packageLockPath: versionPath ? "/var/lib/pacman/db.lck" : ""
        pluginRevision: PluginRegistry.installedRevision
        onRefreshPlugins: PluginRegistry.refresh()
        property var captureBeforeRequest: null
        onPendingChanged: if (pending) {
            captureBeforeRequest = ObsStatus.summary;
            ObsStatus.refresh();
        }
        busy: catalogWindow.opened || settingsWindow.opened || clockWindow.opened || welcome.opened
            || desktopAppearance.opened || timePicker.opened || beautify.opened || pins.entries.length > 0
            || polkit.showing || cleanOverlay.active || PluginRegistry.editing || !!PluginRegistry.menuTarget
            || pluginDesktop.focusedWidgets.length > 0 || PluginRegistry.refreshing || notificationsService.popupIds.length > 0
            || shell.barPointerHeld || shell.settingsDirty || preferences.saving || toggleIdleLock.running
            || shell.dictating || shell.transcribing || ClockAlarms.busy || ClockAlarms.choosingSound || !!ClockAlarms.ringing
            || !ClockTimers.stateLoaded || ClockTimers.saving
            || ObsStatus.reloadBlocked || (pending && ObsStatus.summary === captureBeforeRequest)
            || DesktopData.networkDomain.busy || DesktopData.powerDomain.busy
            || AudioDevices.selectingPorts > 0 || !!AudioDevices.pending
            || ClockTimers.activeAlerts > 0 || FocusTimer.alert.running
            || Object.values(shell.barsByScreen).some(bar => bar.reloadBusy)
    }
    function requestBarReload() { barReload.request(); }
    SettingsWindow {
        id: settingsWindow
        onThemesRequested: shell.showThemes("all")
        networkService: networkOwner
        notifications: notificationsService
        idleEnabled: shell.idleLockEnabled
        onIdleToggleRequested: if (!toggleIdleLock.running) toggleIdleLock.running = true
        foreground: shell.fg; background: shell.barBackground(); accent: shell.activeBg
        onOpenedChanged: if (opened) shell.handbookOpened()
    }
    function showSettings(page) { settingsWindow.show(page); }
    function showCatalog() { catalogWindow.show(); }
    function showThemes(tone) { catalogWindow.showThemes(tone); }
    function showClock(page) { clockWindow.show(page); }
    Catalog {
        id: catalogWindow
        foreground: shell.fg; background: shell.barBackground(); accent: shell.activeBg
        onOpenedChanged: if (opened) shell.handbookOpened()
    }
    ClockWindow {
        id: clockWindow
        foreground: shell.fg; background: shell.barBackground(); accent: shell.activeBg
        onOpenedChanged: if (opened) shell.handbookOpened()
    }
    AlarmOverlay { foreground: SettingsPalette.foreground; background: SettingsPalette.background; accent: SettingsPalette.accent }
    readonly property var _clockTimersRef: ClockTimers
    readonly property var _focusTimerRef: FocusTimer
    LiveWallpaper {}
    ScreenshotPins { id: pins; foreground: shell.fg; background: shell.barBackground() }
    SnapOverlay { foreground: shell.fg; background: shell.barBackground(); accent: shell.activeBg }
    BeautifyWindow { id: beautify; foreground: shell.fg; background: shell.barBackground(); accent: shell.activeBg }
    PluginDesktop {
        id: pluginDesktop
        foreground: shell.fg; background: shell.barBackground(); accent: shell.activeBg
        grid: shell.windowGaps[0]
    }
    RealmEffects {
        accent: shell.activeBg
        defaultScreen: shell.targetScreens()[0] || null
    }
    PolkitPrompt {
        id: polkit
        foreground: shell.fg; background: shell.workspaceMenuBg; accent: shell.activeBg
        defaultScreen: shell.targetScreens()[0] || null
    }
    CleanOverlay {
        id: cleanOverlay
        foreground: shell.fg; background: shell.workspaceMenuBg; accent: shell.activeBg
    }
    ReloadErrorPopup {
        foreground: shell.fg; background: shell.barBackground()
        targetScreen: shell.targetScreens()[0] || null
        barEdge: shell.barEdge
    }

    property int remoteObservers: 0
    readonly property bool remotePanelsOpen: remoteObservers > 0
    PersistentProperties {
        id: barSession
        reloadableId: "barSession"
        property bool statusOpen: false
        property bool barVisible: true
    }
    property alias statusOpen: barSession.statusOpen
    property alias barVisible: barSession.barVisible
    property int barHeight: 30
    // The theme's colors; the Website appearance swaps in the website's palette.
    property color themeFg: "#cdd6f4"
    property color themeActiveFg: "#11111b"
    property color themeActiveBg: "#cdd6f4"
    property color themeMenuBg: "#181824"
    property color themeMenuFg: "#cdd6f4"
    readonly property bool websiteAppearance: barAppearance === "website"
    Binding { target: DesktopStyle; property: "website"; value: shell.websiteAppearance }
    readonly property color fg: websiteAppearance ? SiteStyle.fg : themeFg
    readonly property color activeFg: websiteAppearance ? SiteStyle.primaryInk : themeActiveFg
    readonly property color activeBg: websiteAppearance ? SiteStyle.accent : themeActiveBg
    readonly property color workspaceMenuBg: websiteAppearance ? SiteStyle.card : themeMenuBg
    readonly property color workspaceMenuFg: websiteAppearance ? SiteStyle.fg : themeMenuFg
    readonly property color bg: Qt.rgba(workspaceMenuBg.r, workspaceMenuBg.g, workspaceMenuBg.b, 0.38)
    readonly property color hoverBg: Qt.rgba(fg.r, fg.g, fg.b, 0.15)
    // Text and icons on the bar itself; Blur and Clear pick it from the wallpaper (BarInk.qml).
    BarInk { id: barInk; host: shell }
    readonly property color barFg: barInk.colour
    property bool idleLockEnabled: false
    readonly property string idleLockGlyph: idleLockEnabled ? "󱫗" : "󱫖"
    readonly property string idleLockTooltip: idleLockEnabled ? Eitr.I18n.tr("Idle Lock: On") : Eitr.I18n.tr("Idle Lock: Off")
    function switchIdleLock() { if (!toggleIdleLock.running) toggleIdleLock.running = true; }
    property var battery: PowerService.battery
    readonly property string batteryIcon: battery.status === "Charging" ? "󰂄" : battery.percent < 20 ? "󰁻" : battery.percent < 60 ? "󰁾" : "󰁹"
    property string primaryDisplay: DisplayService.topology.primary
    property var preferredOutputs: DisplayService.topology.preferred
    property string workspaceStyle: "Runes"
    readonly property var workspaceAssignments: WorkspaceModel.assignments(DisplayService.topology.monitors || [], primaryDisplay,
        DesktopStyle.workspaceMode, DesktopStyle.workspaceCount)
    readonly property int workspaceCount: workspaceRows(targetScreens()[0]).length
    function workspaceRows(screen) {
        var monitor = screen ? Hyprland.monitorFor(screen) : Hyprland.focusedMonitor;
        var name = monitor ? monitor.name : primaryDisplay;
        var active = monitor && monitor.activeWorkspace ? monitor.activeWorkspace.id : 1;
        return WorkspaceModel.visibleRows(workspaceAssignments, name, DesktopStyle.workspaceAlwaysShow,
            WorkspaceModel.occupied(Hyprland.toplevels.values, workspaceAssignments).map(workspace => workspace.id), active);
    }
    function workspaceEntry(index, screen) { return workspaceRows(screen)[index] || {id: index + 1, number: index + 1}; }
    readonly property int workspaceItemSize: 24
    readonly property int workspaceItemSpacing: 4
    property string barAppearance: "solid"
    property string barLayout: "unified"
    property bool barPinned: false
    property bool barAutoHide: false
    property bool barDock: true
    property bool barDockPreviews: true
    property bool barCollapseIcons: true
    DockClients { id: dockClients; observing: (shell.barDock || WindowedMode.enabled) && !FocusMode.enabled }
    property string barMediaStyle: "bars"
    property string barClock: "12h"
    // Drop's online lyrics from LRCLIB, off until the owner allows it.
    property bool barMoments: true
    property bool barLyrics: false
    // "all" puts a bar on every display; the main one keeps notifications.
    property string barScreens: "main"
    property var windowGaps: DisplayService.topology.windowGaps
    property var screenGaps: DisplayService.topology.screenGaps
    readonly property bool dynamicLayout: barLayout === "dynamic"
    readonly property bool dropLayout: barLayout === "drop"
    readonly property bool islandsLayout: barLayout === "islands"
    // Islands, Dynamic and Drop float off the screen edge or sit attached to it.
    property string barIslandStyle: "floating"
    // Tabs and Centered meet the screen edge with 45° slopes or straight sides.
    property string barSideStyle: "slopes"
    readonly property bool attachedIslands: barIslandStyle === "attached" && (islandsLayout || dynamicLayout || dropLayout)
    readonly property bool notchLayout: barLayout === "notch"
    readonly property real tabStripThickness: 7
    // Radius of the four bends on each Tabs slope.
    readonly property real tabBendRound: 6
    readonly property bool centeredLayout: barLayout === "centered"
    readonly property bool statusCollapsible: barCollapseIcons && !dynamicLayout && !dropLayout
    readonly property bool iconsOpen: !statusCollapsible || statusOpen
    property string barEdge: "top"
    property string barIconOrderJson: ""
    Binding { target: BarIconOrder; property: "savedOrderJson"; value: shell.barIconOrderJson }
    property bool settingsDirty: false
    property string dragCandidate: ""
    property bool barPointerHeld: false
    readonly property bool verticalBar: barEdge === "left" || barEdge === "right"
    readonly property var desktopApplications: DesktopEntries.applications.values

    // Panels, tooltips and pickers: Clear keeps Blur's tint there so they stay readable.
    function barBackground() {
        return barAppearance === "transparent" || barAppearance === "clear" ? bg : workspaceMenuBg;
    }
    // The bar's own strip and pills: nothing at all in Clear.
    function barSurface() {
        return barAppearance === "clear" ? Qt.rgba(0, 0, 0, 0) : barBackground();
    }

    function barDoubleClick(button) {
        if (button === Qt.LeftButton) updateBarSetting("appearance", preferences.nextAppearance(barAppearance));
        else if (button === Qt.RightButton) updateBarSetting("layout", preferences.nextLayout(barLayout));
    }

    BarPreferences { id: preferences; host: shell; barWindows: barWindows }
    function updateBarSetting(key, value) { preferences.updateBarSetting(key, value); }
    function persistBarSettings() { preferences.persistBarSettings(); }
    function setWorkspaceStyle(style) { preferences.setWorkspaceStyle(style); }

    Process {
        id: idleLockStatus
        command: ["pgrep", "-x", "hypridle"]
        running: true
        onExited: function(code) { shell.idleLockEnabled = code === 0; }
    }

    Timer {
        interval: 30000
        running: true
        repeat: true
        onTriggered: if (!idleLockStatus.running && !toggleIdleLock.running) idleLockStatus.running = true
    }

    Process {
        id: toggleIdleLock
        command: ["bash", Eitr.Paths.code("walker/scripts/actions/toggle/idle-lock.sh")]
        onExited: if (!idleLockStatus.running) idleLockStatus.running = true
    }

    SessionHooks { id: sessionHooks; host: shell }
    function runHook(args) { sessionHooks.runHook(args); }

    UpdatesStatus { id: updatesStatus }
    readonly property alias updates: updatesStatus.updates
    readonly property alias updatesIcon: updatesStatus.updatesIcon
    readonly property alias updatesJustFound: updatesStatus.justFound
    readonly property alias updatesTooltip: updatesStatus.updatesTooltip
    function checkUpdates() { updatesStatus.checkUpdates(); }
    function openSystemUpdate() { updatesStatus.openSystemUpdate(); }
    // Hold-to-talk dictation state (DictationState.qml) drives the recording dot.
    DictationState { id: dictation }
    readonly property alias dictating: dictation.dictating
    readonly property alias transcribing: dictation.transcribing
    readonly property alias dictationLevels: dictation.dictationLevels

    TimePicker { id: timePicker; defaultScreen: shell.targetScreens()[0] || null; foreground: shell.fg; background: shell.barBackground() }
    AppearancePicker {
        id: desktopAppearance
        barFill: shell.workspaceMenuBg; barInk: shell.workspaceMenuFg
        docked: AppearancePlacement.hostsCarousel(mode, shell.barEdge, shell.dropLayout,
            shell.barVisible && !FocusMode.enabled && shell.targetScreens().includes(targetScreen))
        defaultScreen: shell.targetScreens()[0] || null
        onCatalogRequested: tone => shell.showThemes(tone)
    }

    function focusWorkspace(number, screen) {
        var command = WorkspaceModel.navigationCommand(number, screen ? screen.name : "", Quickshell.shellDir + "/scripts/workspaces.py");
        if (command.length) Quickshell.execDetached(command);
    }

    function workspaceActive(index, screen) {
        var monitor = screen ? Hyprland.monitorFor(screen) : Hyprland.focusedMonitor;
        return !!(monitor && monitor.activeWorkspace && monitor.activeWorkspace.id === workspaceEntry(index - 1, screen).id);
    }

    function workspaceLabel(index, screen) {
        if (workspaceStyle === "Glyph") return workspaceActive(index + 1, screen) ? "✦" : "✧";
        return String(workspaceEntry(index, screen).number);
    }

    function workspaceApps(workspaceId) {
        var names = [];
        for (var window of Hyprland.toplevels.values) {
            if (!window.workspace || window.workspace.id !== workspaceId) continue;
            var info = window.lastIpcObject;
            if (info.mapped === false) continue;
            var appId = DockModel.applicationClass((window.wayland && window.wayland.appId) || info.class || info.initialClass || "");
            var entry = desktopApplications.find(app => app.id === appId || app.startupClass === appId)
                || DesktopEntries.heuristicLookup(appId);
            var name = entry ? entry.name : appId;
            if (name && names.indexOf(name) === -1) names.push(name);
        }
        return names.join("\n");
    }

    // display-primary.py owns the choice and reports it as primaryDisplay.
    // This fallback mirrors its choose_primary() order (saved/reported name,
    // first connected machine-local preferred output, else the largest screen)
    // so startup and unmatched names pick the same screen without a bar jump.
    function mainScreen() {
        var screens = Quickshell.screens || [];
        var byName = {};
        var largest = null;
        for (var i = 0; i < screens.length; i++) {
            if (!screens[i])
                continue;
            byName[screens[i].name] = screens[i];
            if (!largest || screens[i].width * screens[i].height > largest.width * largest.height)
                largest = screens[i];
        }
        if (primaryDisplay && byName[primaryDisplay])
            return byName[primaryDisplay];
        for (var j = 0; j < preferredOutputs.length; j++) {
            if (byName[preferredOutputs[j]])
                return byName[preferredOutputs[j]];
        }
        return largest;
    }

    // Bars by screen name, so shortcuts reach the bar of the display in use.
    property var barsByScreen: ({})
    function registerBar(bar) {
        var bars = Object.assign({}, barsByScreen);
        bars[bar.modelData.name] = bar;
        barsByScreen = bars;
    }
    function unregisterBar(bar) {
        var bars = Object.assign({}, barsByScreen);
        if (bars[bar.modelData.name] === bar) delete bars[bar.modelData.name];
        barsByScreen = bars;
    }
    function activeBar(fallback) {
        var focused = Hyprland.focusedMonitor;
        return (focused && barsByScreen[focused.name]) || fallback;
    }
    function isActiveBar(bar) {
        var active = activeBar(null);
        return active ? active === bar : bar.isMainBar;
    }

    // The main display first, then, when the bar is shown on every display, the others.
    function targetScreens() {
        var main = mainScreen();
        if (!main)
            return [];
        if (barScreens !== "all")
            return [main];
        return [main].concat((Quickshell.screens || []).filter(screen => screen && screen !== main));
    }

    FocusStrips { host: shell }
    readonly property string wifiGlyph: networkOwner.glyph
    readonly property string focusNetworkGlyph: networkOwner.focusGlyph

    // Displays without a bar still show notification popups unless they stay on the main one.
    Variants {
        model: notificationsService.popupsOnAllDisplays
            ? (Quickshell.screens || []).filter(screen => screen && shell.targetScreens().indexOf(screen) === -1) : []
        delegate: Component {
            NotificationPopups {
                required property var modelData
                screen: modelData
                besideBar: false
                service: notificationsService
                foreground: shell.fg
                background: shell.barBackground()
                accent: shell.activeBg
                barEdge: shell.barEdge
            }
        }
    }

    Variants {
        id: barWindows
        model: shell.targetScreens()

        delegate: Component {
            BarWindow {
                appearancePicker: desktopAppearance
                host: shell
                networkServiceRef: networkOwner
                notificationsRef: notificationsService
                remoteServiceRef: remoteAccessService
                dockClientsRef: dockClients
                idleLockProcessRef: toggleIdleLock
            }
        }
    }
}
