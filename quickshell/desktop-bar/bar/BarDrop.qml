// qmllint disable Quick.property-changes-parsed
import ".."
import QtQuick

// Drop: one full pill with only the time, centred on the bar's edge. With auto-hide nothing
// stays on screen; revealing drops a small drop in the bar's colour out of the edge, which falls into
// place and swells into the time island (hiding plays it backwards). Clicking the time
// opens the dashboard; DropPillActivity adds what is happening around the time.
Item {
    id: drop
    required property var host
    required property var barHost
    anchors.fill: parent
    z: 1
    visible: barHost.dropLayout && !FocusMode.enabled
    // Takes the bar's pieces one beat after becoming visible, so a layout switching away
    // (Dynamic and Drop move the same clock) has always given them back first.
    property bool holding: false
    onVisibleChanged: {
        if (!visible) { takeItems.stop(); holding = false; }
        else takeItems.restart();
    }
    Timer { id: takeItems; interval: 0; onTriggered: drop.holding = drop.visible }
    Component.onCompleted: if (visible) takeItems.restart()
    Component.onDestruction: { holding = false; state = ""; }
    readonly property var surfaces: [pill, dotReach]
    readonly property alias pillSurface: pill
    readonly property bool vertical: host.verticalBar
    readonly property real length: vertical ? height : width
    // The auto-hide slide drives the morph: 0 is the dot, 1 the pill. Its animation
    // already follows Reduce motion, so the pill follows it without easing of its own.
    readonly property real reveal: barHost.autoHideRef.progress
    readonly property real dotSize: 10
    readonly property real clockExtent: vertical ? barHost.verticalCalendarIcon.height : barHost.centerInfo.width
    // The time plus room for the pill's activity (bell and recording dot before it, the
    // note after it). The pill shifts toward the side with more, so the time itself
    // keeps the screen's exact centre: timeOffset places it within the pill.
    readonly property var clock: vertical ? barHost.verticalCalendarIcon : barHost.centerInfo
    readonly property bool momentActive: !!clock.moment
    readonly property bool showingLyrics: activity.lyricsOpen && !momentActive
    readonly property real pillExtent: momentActive ? Math.max(clockExtent, clock.momentExtent) + 8
        : !vertical && showingLyrics ? activity.lyricsExtent : clockExtent + 8 + activity.leadingSpace + activity.trailingSpace
    // Eased like the pill's length, so the side that is not growing holds still.
    // The open dashboard's card is centred, so it takes no shift.
    property real shift: pill.morphTarget || momentActive ? 0 : (activity.trailingSpace - activity.leadingSpace) / 2
    Behavior on shift { enabled: pill.eased; NumberAnimation { duration: DesktopStyle.motionDuration(320); easing.type: Easing.OutCubic } }
    readonly property real timeOffset: drop.length / 2 - (vertical ? pill.y + pill.height / 2 : pill.x + pill.width / 2)
    // The first 40% of the reveal is the fall out of the edge, the rest the swell.
    readonly property real fall: Math.min(1, reveal / 0.4)
    readonly property real swell: Math.max(0, (reveal - 0.4) / 0.6)
    // Falling, the drop is a little longer than wide; swelling, it becomes the pill.
    readonly property real dropAcross: dotSize * 0.8
    readonly property real dropDepth: dotSize * 1.4
    // The time fades in over the second half of the swell, once the pill can hold it.
    readonly property real contentOpacity: Math.max(0, swell * 2 - 1)
    // Like Dynamic's islands, the pill grows into its dashboard card while it is open.
    // The card follows the dashboard one beat behind: on closing, the island's easing is back
    // on before its size changes, so the card shrinks instead of snapping to the pill. With
    // auto-hide it keeps its size as the bar hides, shrinking straight into the drop rather
    // than settling back into the pill first.
    property real cardExtent: 0
    property real cardDepth: 0
    readonly property bool retracting: cardExtent > 0
    readonly property var carousel: barHost.appearanceCard || null
    readonly property bool dashboardOpened: !!barHost.dropDashboard && barHost.dropDashboard.opened
    readonly property var activeCard: carousel && carousel.opened ? carousel
        : barHost.mediaOptions && barHost.mediaOptions.opened ? barHost.mediaOptions
        : dashboardOpened ? barHost.dropDashboard : null
    property var heldCard: null
    onActiveCardChanged: {
        if (activeCard) {
            heldCard = activeCard;
            return;
        }
        if (host.barAutoHide && heldCard) {
            cardExtent = pill.extent;
            cardDepth = pill.depth;
            Qt.callLater(barHost.autoHideRef.hideNow);
        }
        settleCard.restart();
    }
    Timer {
        id: settleCard
        interval: 0
        onTriggered: {
            if (drop.activeCard) return;
            drop.heldCard = null;
            if (drop.reveal >= 1 && barHost.autoHideRef.shown) drop.cardExtent = 0;
        }
    }
    onRevealChanged: if (retracting && (reveal <= 0 || (reveal >= 1 && !activeCard && barHost.autoHideRef.shown))) cardExtent = 0
    readonly property bool clockCardOpen: clockCard.opened
    readonly property bool canGlance: visible && holding && reveal >= 1 && barHost.autoHideRef.shown
        && !openPanel() && !(carousel && carousel.requested) && !momentActive && !showingLyrics
        && !host.barPointerHeld && !activity.gesturePressed
        && !(barHost.clockActivity.alerting || barHost.clockActivity.flash > 0)
    onCanGlanceChanged: if (!canGlance) pill.hoverExpanded = false

    // The card extends past the narrow strip and shares the pill’s input region.
    HoverHandler { id: pointer; parent: barHost.contentItem }
    readonly property point pillOrigin: {
        const strip = drop.parent;
        const geometry = pill.x + pill.y + strip.x + strip.y;
        return pill.mapToItem(barHost.contentItem, 0, 0);
    }
    readonly property bool pointerInsidePill: pointerOverPill()
    // Let a geometry change settle before it feeds back into hover and the morph.
    onPointerInsidePillChanged: updateHover.restart()
    Timer { id: updateHover; interval: 0; onTriggered: pill.hovered = drop.pointerInsidePill }
    function pointerOverPill() {
        if (!canGlance || !pointer.hovered) return false;
        const local = Qt.point(pointer.point.position.x - pillOrigin.x, pointer.point.position.y - pillOrigin.y);
        if (!pill.contains(local)) return false;
        if (clockCardOpen || (!activity.leadingSpace && !activity.trailingSpace)) return true;
        // Keep the activity glyphs reachable, including the note's drag handle.
        const along = vertical ? local.y : local.x;
        return Math.abs(along - (pill.extent / 2 + timeOffset)) <= clockExtent / 2 + 4;
    }
    Item {
        parent: barHost.contentItem
        x: drop.pillOrigin.x; y: drop.pillOrigin.y
        width: pill.width; height: pill.height
        z: 2
        clip: true
        visible: clockCard.opened
        DynamicClockCard {
            id: clockCard
            anchors.centerIn: parent
            host: drop.host
            clock: drop.clock
            calendar: barHost.calendarMenu
            width: Math.min(preferredWidth, Math.max(1, barHost.width - 2 * barHost.edgeGap))
            height: Math.min(preferredHeight, Math.max(1, barHost.height - 2 * barHost.edgeGap))
            readonly property real across: drop.vertical ? width : height
            opened: drop.canGlance && pill.hoverExpanded
            opacity: opened ? Math.max(0, Math.min(1, (pill.depth / across - 0.55) / 0.45)) : 0
            onDashboardRequested: barHost.togglePanel(barHost.panel("dashboard"))
            onControlsRequested: barHost.panel("dashboard").show("controls")
            onWeatherRequested: barHost.panel("dashboard").showWeather()
        }
    }
    function islandFor(panel) { return panel === barHost.dropDashboard || panel === barHost.mediaOptions || panel === carousel ? pill : null; }
    function openPanel() {
        const pending = barHost.pendingPanel;
        return heldCard || (pending && islandFor(pending) ? pending : null);
    }
    // The dashboard stays centred where it opened while the card grows or shrinks under it.
    function panelOrigin(panel, stripX, stripY) {
        if (!islandFor(panel) || !panel.parent) return Qt.point(stripX, stripY);
        const origin = drop.mapToItem(panel.parent, 0, 0);
        const start = (drop.length - (vertical ? panel.height : panel.width)) / 2;
        const offset = pill.farEdge ? pill.thickness - (vertical ? panel.width : panel.height) : 0;
        return vertical ? Qt.point(origin.x + offset, origin.y + start) : Qt.point(origin.x + start, origin.y + offset);
    }
    DynamicIsland {
        id: pill
        host: drop.host; barHost: drop.barHost
        restingExtent: drop.dropAcross + ((drop.retracting ? drop.cardExtent : drop.pillExtent) - drop.dropAcross) * drop.swell
        fullExtent: restingExtent
        restingDepth: drop.dropDepth + ((drop.retracting ? drop.cardDepth : thickness) - drop.dropDepth) * drop.swell
        // The auto-hide fall follows the slide exactly; growing into the dashboard eases.
        eased: drop.reveal >= 1
        visible: drop.reveal > 0
        panel: drop.openPanel()
        hoverCard: drop.clockCardOpen ? clockCard : null
        x: vertical ? depthOffset : (drop.length - width) / 2 + drop.shift
        y: vertical ? (drop.length - height) / 2 + drop.shift : depthOffset
        // Falls out of the bar's edge: before the fall it sits just beyond the screen.
        readonly property real travel: (1 - drop.fall) * (thickness + drop.dropDepth) * (farEdge ? 1 : -1)
        transform: Translate { x: drop.vertical ? pill.travel : 0; y: drop.vertical ? 0 : pill.travel }
        DropPillActivity {
            id: activity
            parent: pill.content
            visible: drop.holding && !drop.momentActive
            opacity: drop.contentOpacity
            enabled: drop.reveal >= 1 && !pill.morphed
            host: drop.host; barHost: drop.barHost
            timeOffset: drop.timeOffset
        }
        // The drop: the bar's colour with a soft halo, becoming the pill as it swells.
        Item {
            id: dot
            objectName: "dropDot"
            anchors.fill: parent
            opacity: Math.max(0, 1 - drop.swell * 1.6)
            visible: opacity > 0
            Canvas {
                id: halo
                readonly property color accent: pill.fill
                anchors.centerIn: parent
                width: drop.dotSize * 2.6; height: width
                onAccentChanged: requestPaint()
                onPaint: {
                    const context = getContext("2d");
                    context.reset();
                    const middle = width / 2;
                    const glow = context.createRadialGradient(middle, middle, 0, middle, middle, middle);
                    glow.addColorStop(0, Qt.alpha(accent, 0.55));
                    glow.addColorStop(0.45, Qt.alpha(accent, 0.3));
                    glow.addColorStop(1, Qt.alpha(accent, 0));
                    context.fillStyle = glow;
                    context.fillRect(0, 0, width, height);
                }
            }
            Rectangle { anchors.fill: parent; radius: pill.radius; color: pill.fill }
        }
    }
    // A slightly larger target around the dot, from the bar's edge, so the pointer finds
    // it easily; reaching it reveals the bar like the edge sensor does.
    Item {
        id: dotReach
        visible: drop.visible && host.barAutoHide && drop.reveal < 1
        readonly property real along: 28
        readonly property real across: drop.dotSize + 8
        width: vertical ? across : along
        height: vertical ? along : across
        x: vertical ? (pill.farEdge ? drop.width - width : 0) : (drop.width - width) / 2
        y: vertical ? (drop.height - height) / 2 : (pill.farEdge ? drop.height - height : 0)
    }
    // Only the time shows: workspaces, status, media, capture and weather stay hidden
    // while the pill is at rest.
    states: [
        State {
            name: "horizontal"; when: drop.holding && !drop.vertical
            PropertyChanges { target: barHost.barHorizontalCenter; parent: pill.content; opacity: drop.contentOpacity * (drop.showingLyrics ? 0 : 1); enabled: drop.reveal >= 1 && !drop.showingLyrics }
            PropertyChanges { target: barHost.centerInfo; timeOnly: true }
            PropertyChanges { target: barHost.leftGroup; opacity: 0; enabled: false }
            PropertyChanges { target: barHost.rightSide; opacity: 0; enabled: false }
            PropertyChanges { target: barHost.notificationIcon; opacity: 0; enabled: false }
            PropertyChanges { target: barHost.barCapture; opacity: 0; enabled: false }
            PropertyChanges { target: barHost.mediaStrip; opacity: 0; enabled: false; audioEnabled: false }
        },
        State {
            name: "vertical"; when: drop.holding && drop.vertical
            PropertyChanges { target: barHost.verticalMiddle; parent: pill.content; opacity: drop.contentOpacity; enabled: drop.reveal >= 1 }
            PropertyChanges { target: barHost.verticalCalendarIcon; timeOnly: true }
            PropertyChanges { target: barHost.verticalStart; opacity: 0; enabled: false }
            PropertyChanges { target: barHost.verticalEnd; opacity: 0; enabled: false }
            PropertyChanges { target: barHost.verticalCapture; opacity: 0; enabled: false }
            PropertyChanges { target: barHost.verticalMedia; visible: false }
        }
    ]
}
