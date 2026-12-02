import ".."
pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import Quickshell.Io
import Eitr as Eitr
import "../PanelStyle.js" as PanelStyle

Item {
    id: host
    required property var entry
    required property color foreground
    required property color background
    required property color accent
    property bool verticalContent: false
    property bool verticalBar: false
    property bool iconSlot: false
    readonly property bool rotateContent: verticalContent && !(entry.capabilities || []).includes("weather")
    property string clockFormat: PluginRegistry.clockFormat
    property bool active: true
    property bool observing: true
    readonly property bool live: active && observing && visible && enabled && opacity > 0 && !entry.disabled && error === ""
    property bool surface: tile ? styledTile : entry.surface === "panel"
    readonly property bool customTile: tile && entry.look === "custom"
    readonly property bool styledTile: tile && (!customTile || entry.disabled || error !== "")
    readonly property bool barItem: entry.kind === "barItems"
    property string error: ""
    readonly property var menuEntries: api.menuEntries
    property bool keyboardDismissed: false
    readonly property bool acceptsKeyboard: api.acceptsKeyboard
    readonly property bool keyboardFocus: api.keyboardFocus
    function clearKeyboardDismissed() { keyboardDismissed = false; }
    function releaseKeyboardFocus() {
        if (api.keyboardFocus) {
            api.keyboardFocus = false;
            api.keyboardReleased();
        }
    }
    function menuSelect(id) { api.menuTriggered(id); }
    function resetComponentState() {
        error = ""; api.detail = ""; api.menuEntries = [];
        api.keyboardFocus = false; api.acceptsKeyboard = false; keyboardDismissed = false;
    }
    onActiveChanged: if (!active) resetComponentState()
    signal panelRequested(string plugin, string panel)
    signal failed(string plugin)
    readonly property bool tile: entry.kind === "tiles"
    readonly property string detail: entry.disabled ? Eitr.I18n.tr("Disabled") : error !== "" ? Eitr.I18n.tr("Could not load") : api.detail
    implicitWidth: content.item ? content.item.implicitWidth : 0
    readonly property real barContentHeight: content.item ? content.item.implicitHeight : 0
    implicitHeight: tile ? PanelStyle.selectionRowHeight : error !== "" || entry.disabled ? 56 : Math.max(36, content.item ? content.item.implicitHeight : 36)
    activeFocusOnTab: tile || barItem
    function activate() {
        if ((tile || barItem) && entry.panel && !entry.disabled && error === "") panelRequested(entry.plugin, entry.panel);
    }
    Keys.onReturnPressed: activate()
    Keys.onEnterPressed: activate()
    Keys.onSpacePressed: activate()

    // Bar icons may overhang their slot (a count badge on the corner); the bar surface bounds them.
    clip: !barItem
    readonly property string helper: Eitr.Paths.code("walker/scripts/actions/install/plugins.py")
    function fail(message) {
        if (error !== "") return;
        error = String(message);
        PluginRegistry.recordError(entry.plugin, entry.source || entry.qml, 0, error);
        console.warn("Plugin QML", entry.plugin, entry.id, error);
        if (!failure.running) {
            failure.running = true;
        }
        failed(entry.plugin);
    }
    readonly property string dataRoot: {
        const configured = Quickshell.env("XDG_DATA_HOME");
        return configured && configured.startsWith("/") ? configured : Quickshell.env("HOME") + "/.local/share";
    }
    readonly property bool hasInstanceStorage: !!host.entry && host.entry.kind === "widgets"
        && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(host.entry.plugin || "")
        && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(host.entry.id || "")
        && /^[0-9a-f]{8}$/.test(api.instance)
    readonly property string instanceDataPath: hasInstanceStorage
        ? dataRoot + "/eitr/plugin-data/" + host.entry.plugin + "/" + host.entry.id + "/" + api.instance + ".json" : ""
    property var instanceDataValue: ({})
    property bool instanceDataReady: !hasInstanceStorage
    onInstanceDataPathChanged: {
        instanceDataValue = ({});
        instanceDataReady = instanceDataPath === "";
        if (instanceDataPath === "") api.instanceDataLoaded();
    }
    FileView {
        id: instanceStore
        path: host.instanceDataPath
        atomicWrites: true
        watchChanges: false
        printErrors: false
        onLoaded: {
            try {
                const parsed = JSON.parse(text());
                host.instanceDataValue = parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : ({});
            } catch (parseError) {
                host.instanceDataValue = ({});
            }
            host.instanceDataReady = true;
            api.instanceDataLoaded();
        }
        onLoadFailed: {
            host.instanceDataValue = ({});
            host.instanceDataReady = true;
            api.instanceDataLoaded();
        }
    }
    readonly property bool hasHardwareCapability: !!(host.entry && (host.entry.capabilities || []).indexOf("hardware") !== -1)
    HardwareConsumer {
        id: hardwareConsumer
        active: host.live && host.hasHardwareCapability
    }
    QtObject {
        id: api
        property string detail: ""
        property var menuEntries: []
        signal menuTriggered(string id)
        readonly property string instance: host.entry && host.entry.geometry && host.entry.geometry.instance ? String(host.entry.geometry.instance) : ""
        readonly property string surface: host.surface ? "panel" : "none"
        readonly property var instanceData: host.instanceDataValue
        readonly property bool instanceDataReady: host.instanceDataReady
        signal instanceDataLoaded()
        function saveInstanceData(value) {
            if (!host.hasInstanceStorage || value === null || typeof value !== "object" || Array.isArray(value)) return false;
            try {
                const encoded = JSON.stringify(value);
                if (!encoded || encoded.length > 262144) return false;
                host.instanceDataValue = JSON.parse(encoded);
                instanceStore.setText(encoded + "\n");
                return true;
            } catch (saveError) {
                return false;
            }
        }
        property bool acceptsKeyboard: false
        property bool keyboardFocus: false
        signal keyboardReleased()
        onKeyboardFocusChanged: if (keyboardFocus) host.keyboardDismissed = false
        function releaseKeyboard() {
            host.keyboardDismissed = true;
            host.releaseKeyboardFocus();
        }
        readonly property var hardware: host.hasHardwareCapability ? hardwareConsumer.hardware : null
        function setMenu(entries) {
            if (!Array.isArray(entries) || entries.length > 20) return;
            const ids = [];
            const result = [];
            for (const entry of entries) {
                if (!entry || typeof entry.id !== "string" || !/^[a-z0-9-]{1,64}$/.test(entry.id)
                    || ids.indexOf(entry.id) !== -1 || typeof entry.text !== "string" || !entry.text.trim()
                    || entry.text.length > 72 || /[\x00-\x1f\x7f]/.test(entry.text)
                    || (entry.checked !== undefined && typeof entry.checked !== "boolean")
                    || (entry.group !== undefined && (typeof entry.group !== "string" || !entry.group.trim()
                        || entry.group.length > 32 || /[\x00-\x1f\x7f]/.test(entry.group)))) return;
                ids.push(entry.id);
                result.push({id: entry.id, text: entry.text, checked: entry.checked === true, group: entry.group || ""});
            }
            menuEntries = result;
        }
        property int spectrumBars: 64
        property bool spectrumSmoothing: false
        property int spectrumFrameRate: 30
        readonly property var spectrum: spectrumConsumer.spectrum
        readonly property bool audioActive: spectrumConsumer.audioActive
        readonly property string streamLine: host.latestLine
        signal streamReceived(string line)
        readonly property color foreground: host.foreground
        readonly property color background: host.background
        readonly property color accent: host.accent
        readonly property var palette: PluginRegistry.palette
        signal themeChanged()
        onPaletteChanged: themeChanged()
        onForegroundChanged: themeChanged()
        onBackgroundChanged: themeChanged()
        onAccentChanged: themeChanged()
        onFontFamilyChanged: themeChanged()
        onRadiusChanged: themeChanged()
        readonly property bool observed: host.live
        readonly property bool verticalBar: host.verticalBar
        readonly property bool compactBarItem: host.verticalBar || host.iconSlot
        // Eitr's own controls, already themed, so plugins look and behave like the rest of the
        // desktop: instantiate with a Loader (sourceComponent) and set the rest in onLoaded.
        readonly property var controls: ({dropdown: hostDropdown, button: hostButton, textField: hostTextField, textArea: hostTextArea, toggle: hostSwitch, countBadge: hostCountBadge})
        readonly property Component weatherWidgetComponent: (host.entry.capabilities || []).includes("weather") ? weatherView : null
        readonly property string clockFormat: host.clockFormat
        readonly property string fontFamily: DesktopFonts.family
        readonly property int bodySize: PanelStyle.bodySize
        readonly property int captionSize: PanelStyle.captionSize
        readonly property int headingSize: PanelStyle.headingSize
        readonly property int barTextSize: PanelStyle.barTextSize
        readonly property real radius: DesktopStyle.radius(PanelStyle.controlRadius)
        readonly property string title: host.entry.title
        readonly property string icon: host.entry.icon || ""
        readonly property bool loading: data.running
        readonly property string dataText: dataOutput.text
        readonly property string dataError: dataErrorOutput.text
        function runDataCommand() {
            if (host.active && host.entry.dataCommand && !data.running && !host.entry.disabled && host.error === "") data.running = true;
        }
        function openPanel(panelId) { host.panelRequested(host.entry.plugin, panelId); }
        function reportError(message) { host.fail(message); }
    }
    Component { id: hostDropdown; ChoiceDropdown { foreground: api.foreground; background: api.background; gold: api.accent } }
    Component { id: hostButton; PanelButton { foreground: api.foreground; text: "" } }
    Component { id: hostTextField; PanelTextField { foreground: api.foreground; accent: api.accent } }
    Component { id: hostTextArea; PanelTextArea { foreground: api.foreground; accent: api.accent } }
    Component { id: hostCountBadge; CountBadge { accent: api.accent; ring: api.background } }
    Component { id: hostSwitch; PanelSwitch { foreground: api.foreground; accent: api.accent } }
    Component {
        id: weatherView
        WeatherWidget {
            host: ({fg: api.foreground, barFg: api.foreground, workspaceMenuBg: api.background})
            autoRefresh: api.observed
            compact: api.compactBarItem
            onTemperatureChanged: api.detail = temperature
            onClicked: api.openPanel("forecast")
        }
    }
    SpectrumConsumer {
        id: spectrumConsumer
        active: host.live && (host.entry.capabilities || []).indexOf("audio-spectrum") !== -1
        bars: Math.max(8, Math.min(128, api.spectrumBars))
        frameRate: api.spectrumFrameRate
        plugin: true
        smoothing: api.spectrumSmoothing
    }
    property string latestLine: ""
    property bool streamFailed: false
    property int streamRetryDelay: 500
    onLiveChanged: if (!live) { streamRetry.stop(); streamFailed = false; streamRetryDelay = 500; latestLine = ""; }
    Process {
        id: stream
        command: ["python3", host.helper, "ui-stream", host.entry.plugin, host.entry.id]
        running: host.live && !!host.entry.dataStream && !host.streamFailed
        stdout: SplitParser {
            onRead: line => {
                host.latestLine = line;
                api.streamReceived(line);
            }
        }
        onExited: if (host.live) { host.streamFailed = true; streamRetry.start(); }
    }
    Timer {
        id: streamStable; interval: 10000; running: stream.running
        onTriggered: if (stream.running) host.streamRetryDelay = 500
    }
    Timer {
        id: streamRetry; interval: host.streamRetryDelay
        onTriggered: {
            host.streamRetryDelay = Math.min(30000, host.streamRetryDelay * 2);
            host.streamFailed = false;
        }
    }
    HoverHandler { id: hover }
    Rectangle {
        visible: host.surface
        anchors.fill: parent
        radius: DesktopStyle.radius(PanelStyle.controlRadius)
        color: host.tile ? Qt.alpha(host.foreground, PanelStyle.selectionAlpha(false, hover.hovered || host.activeFocus)) : host.background
        border.width: host.tile ? PanelStyle.selectionBorderWidth(false) : 0
        border.color: Qt.alpha(host.foreground, PanelStyle.selectionBorderAlpha)
    }
    MouseArea {
        // Hidden, not just disabled, in panels and widgets: a disabled MouseArea still sets
        // the cursor and would hide the plugin's own pointer cursors underneath it.
        anchors.fill: parent; visible: host.tile || host.barItem; z: 2
        cursorShape: host.entry.panel ? Qt.PointingHandCursor : Qt.ArrowCursor
        // A click on a bar icon takes no focus, so no focus ring; Tab still shows it.
        onClicked: { if (!host.barItem) host.forceActiveFocus(); host.activate(); }
    }
    Loader {
        id: content
        x: host.styledTile ? host.width - width - PanelStyle.selectionActionInset : (host.width - width) / 2
        y: (host.height - height) / 2
        height: host.rotateContent ? host.width : host.height
        rotation: host.rotateContent ? 90 : 0
        width: host.styledTile ? Math.min(96, item ? item.implicitWidth : 0) : host.rotateContent ? host.height : host.width
        z: host.barItem ? -1 : 0
        active: host.active && !host.entry.disabled && host.error === ""
        asynchronous: true
        onActiveChanged: if (active) load()
        // A replacement component gets a fresh API state, even in an open panel.
        Connections {
            target: host
            function onEntryChanged() {
                if (host.entry.source === content.loadedSource) return;
                const wasActive = content.active;
                host.resetComponentState();
                if (wasActive && content.active && host.entry.source !== content.loadedSource) content.load();
            }
        }
        Component.onCompleted: if (active) load()
        property string loadedSource: ""
        function load() {
            PluginRegistry.registerSource(host.entry);
            loadedSource = host.entry.source;
            setSource(host.entry.source, {api: api});
        }
        onStatusChanged: {
            if (status === Loader.Error) Qt.callLater(function() {
                if (content.status === Loader.Error) host.fail("Could not load " + host.entry.qml);
            });
            if (status === Loader.Ready) {
                if (!item || !item.hasOwnProperty("api")) host.fail("Component must declare required property var api");
                else api.runDataCommand();
            }
        }
    }
    Rectangle {
        anchors.fill: parent; z: 3
        visible: host.activeFocus && (host.tile || host.barItem)
        color: "transparent"; border.width: 2; border.color: host.accent
        radius: DesktopStyle.radius(PanelStyle.controlRadius)
    }
    Text {
        visible: host.styledTile
        x: PanelStyle.selectionInset; width: PanelStyle.selectionIconSize
        anchors.verticalCenter: parent.verticalCenter
        horizontalAlignment: Text.AlignHCenter
        text: host.entry.icon || ""; textFormat: Text.PlainText
        color: host.foreground; font.family: PanelStyle.fontFamily; font.pixelSize: PanelStyle.selectionIconSize
    }
    Column {
        visible: host.styledTile
        x: PanelStyle.selectionTextInset
        width: Math.max(0, host.width - x - content.width - 2 * PanelStyle.selectionActionInset)
        anchors.verticalCenter: parent.verticalCenter
        spacing: PanelStyle.selectionDetailGap
        Text {
            width: parent.width; text: host.entry.title; textFormat: Text.PlainText; elide: Text.ElideRight
            color: host.foreground; font.family: DesktopFonts.family; font.pixelSize: PanelStyle.bodySize
        }
        Text {
            width: parent.width; visible: text !== ""; text: host.detail; textFormat: Text.PlainText; elide: Text.ElideRight
            color: host.foreground; opacity: PanelStyle.secondaryTextOpacity
            font.family: DesktopFonts.family; font.pixelSize: PanelStyle.captionSize
        }
    }
    Text {
        anchors.fill: parent; anchors.margins: PanelStyle.selectionInset
        visible: !host.tile && (host.error !== "" || host.entry.disabled)
        text: host.entry.disabled ? Eitr.I18n.tr("Disabled") : Eitr.I18n.tr("Could not load")
        textFormat: Text.PlainText; wrapMode: Text.Wrap
        color: host.foreground; font.family: DesktopFonts.family; font.pixelSize: PanelStyle.captionSize
    }
    HoverHandler { id: statusHover }
    BarTooltip {
        target: host; hovered: statusHover.hovered && (host.entry.disabled || host.error !== "")
        text: host.entry.disabled ? Eitr.I18n.tr("Re-enable with eitr plugin enable-ui {plugin}", {plugin: host.entry.plugin})
            : Eitr.I18n.tr("Reopen to retry; disabled after 3 failures")
        foreground: host.foreground; background: host.background
    }
    Process {
        id: data
        command: ["python3", host.helper, "ui-data", host.entry.plugin, host.entry.id]
        stdout: StdioCollector { id: dataOutput }
        stderr: StdioCollector { id: dataErrorOutput }
    }
    Process {
        id: failure
        command: ["python3", host.helper, "ui-failure", host.entry.plugin, host.entry.commit]
        stdinEnabled: true
        onStarted: { write(host.error); stdinEnabled = false; }
    }
    Timer {
        interval: host.entry.refreshInterval || 1000
        running: host.active && !!host.entry.refreshInterval && host.error === "" && !host.entry.disabled
        repeat: true
        onTriggered: api.runDataCommand()
    }
}
