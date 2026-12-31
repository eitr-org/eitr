import ".."
import QtQuick
import Eitr as Eitr

Item {
    id: centerSection
    required property var host
    required property var barHost
    required property var hardwareStatusRef
    required property var mediaMenuRef
    required property var obsMenuRef
    required property var recordingMenuRef
    required property var verticalCalendarIconRef
    required property var verticalWeatherIconRef
    required property var workspacesRef
    readonly property alias centerInfoItem: centerInfo
    readonly property alias barCaptureItem: barCapture
    readonly property alias barPinItem: barPin
    readonly property alias mediaStripItem: mediaStrip
    readonly property alias barWeatherItem: barWeather
    readonly property alias calendarMenuItem: calendarMenu
    readonly property alias weatherMenuItem: weatherMenu
    readonly property alias clockPluginsItem: clockPlugins
    anchors.alignWhenCentered: false
    anchors.fill: parent
    BarZoneItems {
        id: clockPlugins
        host: centerSection.host
        barHost: centerSection.barHost
        zone: "clockStart"
        vertical: false
        observing: !barHost.dynamicLayout || (barHost.dynamicSurfaces ? barHost.dynamicSurfaces.middleIsland.expanded : false)
        slotSpacing: barHost.itemGap
        open: !barHost.dropLayout && barHost.expanded
        clipReveal: true
        reveal: barHost.dynamicLayout ? ((barHost.dynamicSurfaces ? barHost.dynamicSurfaces.middleIsland.expanded : false) ? 1 : 0) : 1
        Behavior on reveal { NumberAnimation { duration: DesktopStyle.motionDuration(320); easing.type: Easing.OutCubic } }
        opacity: reveal
        enabled: opacity > 0
        anchors.right: centerInfo.left
        anchors.rightMargin: barHost.islandsLayout ? barHost.islandSpacing + (barHost.islandSurfaces ? barHost.islandSurfaces.aroundClock : 0) : barHost.centeredLayout ? barHost.itemGap : 6
        anchors.verticalCenter: centerInfo.verticalCenter
        onPanelRequested: function(plugin, panel, target) { barHost.openPluginPanel(plugin, panel, target); }
    }

    ClockButton {

        host: centerSection.host
        id: centerInfo
        activity: barHost.clockActivity
        anchors.alignWhenCentered: false
        anchors.centerIn: parent
        anchors.horizontalCenterOffset: barHost.centeredLayout ? (barHost.leadingReveal - barHost.trailingReveal) / 2
            : barHost.dropLayout ? (barHost.dropSurfaces ? barHost.dropSurfaces.timeOffset : 0) : 0
        anchors.verticalCenterOffset: 0
        // Drop opens its dashboard; every other layout the calendar.
        onClicked: barHost.togglePanel(barHost.dropLayout ? barHost.panel("dashboard") : calendarMenu)
        // Drop: a right click goes straight to the quick controls.
        onRightClicked: if (barHost.dropLayout) barHost.panel("dashboard").show("controls")
    }

    CaptureIndicator {

        host: centerSection.host
        id: barCapture
        anchors.right: clockPlugins.width > 0 ? clockPlugins.left : centerInfo.left
        anchors.rightMargin: (shown ? (barHost.islandsLayout ? barHost.islandSpacing : barHost.centeredLayout ? barHost.itemGap : 6) : 0)
            + (barHost.islandsLayout ? (clockPlugins.width <= 0 ? (barHost.islandSurfaces ? barHost.islandSurfaces.aroundClock : 0) : (barHost.islandSurfaces ? barHost.islandSurfaces.beforeClockPlugins : 0)) : 0)
        anchors.verticalCenter: parent.verticalCenter
        recording: obsMenuRef.obsState.recording || obsMenuRef.obsState.streaming
        recordingPaused: obsMenuRef.obsState.paused && !obsMenuRef.obsState.streaming
        streaming: obsMenuRef.obsState.streaming
        dictating: centerSection.host.dictating
        transcribing: centerSection.host.transcribing
        dictationLevels: centerSection.host.dictationLevels
        onRecordingClicked: barHost.togglePanel(recordingMenuRef)
        activity: barHost.clockActivity
        onMeetingClicked: calendarMenu.showDay(new Date())
        onTimerClicked: barHost.showClock(barHost.clockActivity ? barHost.clockActivity.timerPage : "timers")
        onBellClicked: barHost.showKind("notifications")
        centered: barHost.islandsLayout || barHost.dynamicLayout
    }

    StatusIcon {

        host: centerSection.host
        id: barPin
        visible: barHost.centeredLayout && barHost.expanded
        anchors.right: barCapture.left
        anchors.rightMargin: barHost.islandsLayout ? barHost.islandSpacing : barHost.centeredLayout ? barHost.itemGap : 6
        anchors.verticalCenter: parent.verticalCenter
        icon: centerSection.host.barPinned ? "󰐃" : "󰐄"
        tooltip: centerSection.host.barPinned ? Eitr.I18n.tr("Unpin bar") : Eitr.I18n.tr("Pin bar open")
        open: true; clickable: true
        onClicked: centerSection.host.updateBarSetting("pinned", centerSection.host.barPinned ? "no" : "yes")
    }

    MediaStrip {
        id: mediaStrip
        mediaStyle: centerSection.host.barMediaStyle
        mediaSize: centerSection.host.barMediaSize || "medium"
        host: centerSection.host
        audioEnabled: centerSection.host.barVisible && !centerSection.host.verticalBar && barHost.expanded
        opacity: barHost.expanded ? 1 : 0
        enabled: barHost.expanded
        anchors.right: barHost.centeredLayout ? barPin.left : barCapture.left
        anchors.rightMargin: barHost.islandsLayout ? barHost.islandSpacing : barHost.centeredLayout ? barHost.itemGap : 12
        anchors.verticalCenter: parent.verticalCenter
        itemSpacing: barHost.centeredLayout ? barHost.itemGap : 1
        indicatorSpacing: barHost.centeredLayout ? barHost.itemGap : 6
        availableWidth: barHost.centeredLayout
            ? Math.max(0, barHost.width / 2 - centerInfo.width / 2 - barHost.clockPluginExtent - workspacesRef.width - hardwareStatusRef.width - barPin.width - barCapture.width - barHost.itemGap * (barCapture.shown ? 5 : 4) - barHost.endPadding)
            : Math.max(0, centerInfo.x - barHost.clockPluginExtent - hardwareStatusRef.mapToItem(centerInfo.parent, hardwareStatusRef.width, 0).x - (barHost.islandsLayout ? 2 * barHost.islandSpacing + (barCapture.shown ? barCapture.width + barHost.islandSpacing : 0) : 24))
        foreground: centerSection.host.barFg
        background: centerSection.host.workspaceMenuBg
        onDetailsRequested: barHost.toggleKind("media")
        onOptionsRequested: barHost.toggleKind("mediaOptions")
    }

    Item {
        anchors.left: centerInfo.right
        anchors.leftMargin: barHost.islandsLayout ? (barHost.islandSurfaces ? barHost.islandSurfaces.aroundClock : 0) : 0
        anchors.verticalCenter: centerInfo.verticalCenter
        width: barHost.dropLayout || barWeather.width <= 0 ? 0 : barHost.dynamicLayout ? (barHost.dynamicSurfaces ? barHost.dynamicSurfaces.weatherReveal : 0) : barHost.notchLayout ? barHost.weatherReveal : (barHost.islandsLayout ? barHost.islandSpacing : barHost.centeredLayout ? barHost.itemGap : 6) + barWeather.width
        height: barWeather.height
        clip: barHost.dropLayout || barHost.notchLayout || barHost.dynamicLayout
        BarZoneItems {
            id: barWeather
            host: centerSection.host
            barHost: centerSection.barHost
            zone: "clockEnd"
            vertical: false
            observing: !barHost.dynamicLayout || (barHost.dynamicSurfaces ? barHost.dynamicSurfaces.middleIsland.expanded : false)
            x: parent.width - width
            slotSpacing: barHost.itemGap
            open: !barHost.dropLayout && barHost.expanded
            opacity: barHost.expanded ? 1 : 0
            enabled: barHost.expanded
            onPanelRequested: function(plugin, panel, target) { barHost.openPluginPanel(plugin, panel, target); }
        }
    }

    CalendarMenu {
        id: calendarMenu
        surfaceColor: centerSection.host.barBackground()
        target: centerSection.host.verticalBar ? verticalCalendarIconRef : centerInfo
        barEdge: centerSection.host.barEdge
        centered: true
        accent: centerSection.host.activeBg
        foreground: centerSection.host.fg
        background: centerSection.host.workspaceMenuBg
    }

    WeatherMenu {
        id: weatherMenu
        readonly property string weatherZone: barHost.iconZone ? (barHost.iconZone("weather:weather") || "clockEnd") : "clockEnd"
        surfaceColor: centerSection.host.barBackground()
        target: barHost.iconTarget ? barHost.iconTarget("weather:weather", centerSection.host.verticalBar ? verticalWeatherIconRef : centerInfo) : (centerSection.host.verticalBar ? verticalWeatherIconRef : centerInfo)
        morphAnchor: barHost.iconTarget ? barHost.iconTarget("weather:weather", centerSection.host.verticalBar ? verticalWeatherIconRef : barWeather) : (centerSection.host.verticalBar ? verticalWeatherIconRef : barWeather)
        barEdge: centerSection.host.barEdge
        leftAligned: weatherZone === "left"
        centered: weatherZone === "clockStart" || weatherZone === "clockEnd"
        accent: centerSection.host.activeBg
        foreground: centerSection.host.fg
        background: centerSection.host.workspaceMenuBg
    }

}
