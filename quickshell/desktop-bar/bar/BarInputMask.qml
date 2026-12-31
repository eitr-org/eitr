import ".."
import QtQuick
import Quickshell

Region {
    required property var host
    required property var barHost
    required property var edgeSensorRef
    required property var tabStripRef
    required property var barContentsRef
    required property var slideSettledRef
    required property var leadingTabRef
    required property var notchTabRef
    required property var trailingTabRef

    id: dockInput
    width: 0; height: 0
    // Focus hides the bar but keeps its window: hiding the window crashes Quickshell.
    // The mask follows item geometry but not the auto-hide slide's transform; changing this
    // empty region when the slide starts and settles rebuilds the mask at the final position.
    Region { item: barHost.autoHideRef.progress === 0 || barHost.autoHideRef.progress === 1 ? slideSettledRef : null }
    // Moving the bar to another edge moves its whole strip while the pills keep their place
    // inside it, so the regions would stay at the old edge: pulse this one to rebuild them
    // at once and again once the strip has settled.
    property string edge: host.barEdge
    property bool edgeMoving: false
    onEdgeChanged: { edgeMoving = true; edgeSettled.restart(); }
    property Timer edgeSettled: Timer { interval: 200; onTriggered: dockInput.edgeMoving = false }
    Region { item: dockInput.edgeMoving ? slideSettledRef : null }
    Region { item: edgeSensorRef.visible && !FocusMode.enabled ? edgeSensorRef : null }
    Region { item: host.barPointerHeld && !FocusMode.enabled ? barHost.contentItem : null }
    Region { item: FocusMode.enabled ? null : host.notchLayout ? tabStripRef : host.centeredLayout || host.islandsLayout || host.dynamicLayout || host.dropLayout ? null : barContentsRef }
    Region { item: barHost.appearanceOpen ? barHost.contentItem : null }
    IslandMask { surfaces: barHost.choicePopups || [] }
    IslandMask { surfaces: barHost.islandSurfaces ? barHost.islandSurfaces.children : [] }
    IslandMask { surfaces: barHost.dynamicSurfaces ? barHost.dynamicSurfaces.surfaces : [] }
    IslandMask { surfaces: barHost.dropSurfaces ? barHost.dropSurfaces.surfaces : [] }
    IslandMask { surfaces: barHost.dropDashboard ? barHost.dropDashboard.railSurfaces : [] }
    CenteredBarMask { surface: barHost.centeredOutline; edge: host.barEdge; depth: barHost.normalThickness; bendRound: host.tabBendRound; straight: host.barSideStyle === "straight" }
    Region { item: host.notchLayout && !FocusMode.enabled ? leadingTabRef : null }
    Region { item: host.notchLayout && !FocusMode.enabled ? notchTabRef : null }
    Region { item: host.notchLayout && !FocusMode.enabled ? trailingTabRef : null }
    Region { item: barHost.wifiMenu.opened ? barHost.wifiMenu : null }
    Region { item: barHost.bluetoothMenu.opened ? barHost.bluetoothMenu : null }
    Region { item: barHost.brightnessMenu.opened ? barHost.brightnessMenu : null }
    Region { item: barHost.volumeMenu.opened ? barHost.volumeMenu : null }
    Region { item: barHost.streamingMenu.opened ? barHost.streamingMenu : null }
    Region { item: barHost.keyboardMenu.opened ? barHost.keyboardMenu : null }
    Region { item: barHost.calendarMenu.opened ? barHost.calendarMenu : null }
    Region { item: barHost.weatherMenu.opened ? barHost.weatherMenu : null }
    Region { item: barHost.hardwareMenu.opened ? barHost.hardwareMenu : null }
    Region { item: barHost.aiMenu.opened ? barHost.aiMenu : null }
    Region { item: barHost.obsMenu.opened ? barHost.obsMenu : null }
    Region { item: barHost.recordingMenu.opened ? barHost.recordingMenu : null }
    Region { item: barHost.workspaceMenu.opened ? barHost.workspaceMenu : null }
    Region { item: (barHost.notificationCenter ? barHost.notificationCenter.opened : false) ? barHost.notificationCenter : null }
    Region { item: (barHost.controlCenter ? barHost.controlCenter.opened : false) ? barHost.controlCenter : null }
    Region { item: (barHost.mediaMenu ? barHost.mediaMenu.opened : false) ? barHost.mediaMenu : null }
    Region { item: barHost.mediaOptions && barHost.mediaOptions.opened ? barHost.mediaOptions : null }
    Region { item: (barHost.batteryMenu ? barHost.batteryMenu.opened : false) ? barHost.batteryMenu : null }
    Region { item: barHost.pluginPanel && barHost.pluginPanel.opened ? barHost.pluginPanel : null }
}
