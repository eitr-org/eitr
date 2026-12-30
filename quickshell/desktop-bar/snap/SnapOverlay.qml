import ".."
import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Wayland
import "../PanelStyle.js" as PanelStyle

PanelWindow {
    id: overlay
    required property color background
    required property color foreground
    required property color accent
    // Output id, local rectangle, invitation number, then either candidate
    // addresses or the bar rectangle, icons and current layout/zone.
    property var message: []
    property string partial: ""
    readonly property var zone: message[1] || []
    readonly property int token: message[2] || 0
    readonly property bool assisting: token > 0
    readonly property var bar: assisting ? [] : message[3] || []
    readonly property var candidates: assisting ? Hyprland.toplevels.values.filter(window =>
        message[3].includes(address(window))) : []
    readonly property var output: message.length ? Quickshell.screens.find(display => {
        const monitor = Hyprland.monitorFor(display);
        return monitor && monitor.id === message[0];
    }) : null

    function address(window) {
        return "0x" + String(window.address).replace(/^0x/, "");
    }
    function reply(window) {
        if (!assisting) return;
        const target = window ? address(window) : "";
        if (target && !/^0x[0-9a-f]+$/i.test(target)) return;
        const args = String(token) + (target ? ',"' + target + '"' : "");
        message = [];
        Quickshell.execDetached(["hyprctl", "eval",
            "if eitr_windowed and eitr_windowed.snap then eitr_windowed.snap.choose(" + args + ") end"]);
    }
    function receive(data) {
        if (data.startsWith("+")) {
            partial += data.slice(1);
            return;
        }
        const complete = partial + data;
        partial = "";
        try {
            const packet = JSON.parse(complete);
            message = Array.isArray(packet) ? packet : [];
            if (assisting) Hyprland.refreshToplevels();
        } catch (error) { message = []; }
    }
    Connections {
        target: Hyprland
        function onRawEvent(event) {
            if (event.name === "configreloaded") {
                overlay.partial = "";
                overlay.message = [];
            } else if (event.name === "eitrsnap") overlay.receive(event.data);
        }
    }
    screen: output || null
    visible: !!output && (!assisting || candidates.length > 0)
    color: "transparent"
    anchors { top: true; bottom: true; left: true; right: true }
    exclusionMode: ExclusionMode.Ignore
    WlrLayershell.namespace: "desktop-snap"
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: assisting ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None
    mask: Region { item: overlay.assisting ? picker : null }
    // A drag ends with a button release; arming the grab a moment later keeps
    // that release from clearing it and closing the picker as it opens.
    property bool grabArmed: false
    onAssistingChanged: {
        grabArmed = false;
        if (assisting) armGrab.restart();
    }
    Timer { id: armGrab; interval: 150; onTriggered: overlay.grabArmed = overlay.assisting }
    HyprlandFocusGrab {
        active: overlay.assisting && overlay.visible && overlay.grabArmed
        windows: [overlay]
        onCleared: overlay.reply(null)
    }
    Rectangle {
        x: overlay.zone[0] || 0; y: overlay.zone[1] || 0
        width: overlay.zone[2] || 0; height: overlay.zone[3] || 0
        visible: !overlay.assisting && width > 0
        radius: DesktopStyle.radius(PanelStyle.cornerRadius)
        color: Qt.alpha(overlay.accent, 0.26)
        border.color: overlay.accent; border.width: 2
        opacity: visible ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: DesktopStyle.motionDuration(320) } }
    }
    SnapBar {
        x: overlay.bar[0] || 0
        y: (overlay.bar[1] || 0) - (1 - progress) * (height + (overlay.bar[1] || 0))
        width: overlay.bar[2] || 0; height: overlay.bar[3] || 0
        icons: overlay.message[4] || []
        layout: overlay.message[5] || 0; zone: overlay.message[6] || 0
        foreground: overlay.foreground; background: overlay.background; accent: overlay.accent
        property real progress: width > 0 ? 1 : 0
        Behavior on progress { enabled: overlay.bar.length > 0; NumberAnimation { duration: DesktopStyle.motionDuration(320); easing.type: Easing.OutCubic } }
    }
    SnapAssist {
        id: picker
        x: overlay.zone[0] || 0; y: overlay.zone[1] || 0
        width: overlay.zone[2] || 0; height: overlay.zone[3] || 0
        visible: overlay.assisting
        windows: overlay.candidates
        foreground: overlay.foreground; background: overlay.background; accent: overlay.accent
        onPicked: window => overlay.reply(window)
        onDismissed: overlay.reply(null)
        onVisibleChanged: if (visible) forceActiveFocus()
    }
}
