import ".."
import Eitr as Eitr
import QtQuick
import "../PanelStyle.js" as PanelStyle
import "../AiSelectionModel.js" as Selection
import "../AiUsagePace.js" as Pace
import Quickshell
import Quickshell.Io

ThemedPopup {
    id: menu
    property real nowSeconds: Date.now() / 1000
    Timer {
        interval: 60000
        running: menu.opened
        repeat: true
        onTriggered: menu.nowSeconds = Date.now() / 1000
    }
    function fullLabel(minutes) {
        if (minutes < 60) return Eitr.I18n.tr("Full in about {minutes} min", {minutes: minutes});
        return Eitr.I18n.tr("Full in about {hours} h", {hours: Math.round(minutes / 60)});
    }
    property bool pluginAvailable: true
    onPluginAvailableChanged: if (!pluginAvailable) opened = false
    waitForFreshData: true
    implicitWidth: 468
    property int maximumHeight: 1000
    implicitHeight: Math.min(maximumHeight, Math.max(300,
        content.implicitHeight + 64 + hero.height + 10 + 16 + aiFooter.height + 8 + footer.implicitHeight + 16 + 2))
    property var usage: ({providers: []})
    property var openedProviders: []
    property bool selectionReady: false
    property bool selectionWritable: false
    readonly property var shownProviders: Selection.shownProviders(usage.providers)
    readonly property var availableProviders: shownProviders.map(providerData => providerData.name)
    function toggleProvider(name) {
        openedProviders = Selection.toggle(availableProviders, openedProviders, name);
        if (selectionWritable)
            selectionSettings.setText(JSON.stringify({version: 1, openedProviders: openedProviders}) + "\n");
    }
    FileView {
        id: selectionSettings
        path: Quickshell.env("XDG_RUNTIME_DIR") ? Quickshell.env("XDG_RUNTIME_DIR") + "/eitr-ai-usage-open.json" : ""
        atomicWrites: true
        printErrors: false
        onLoaded: {
            try {
                menu.openedProviders = Selection.restore(Eitr.Paths.settings(text()));
                menu.selectionWritable = true;
            } catch (error) {
                console.warn("Invalid AI usage session settings:", error);
            }
            menu.selectionReady = true;
        }
        onLoadFailed: function(error) {
            menu.selectionWritable = !!path && error === FileViewError.FileNotFound;
            menu.selectionReady = true;
        }
    }
    property bool freshReceived: false
    property string usageToken: ""
    readonly property var snapshot: DesktopData.topics["ai.usage"]
    readonly property bool loading: !!(snapshot && snapshot.inFlight)
    property string status: "Checking usage..."
    function refresh() {
        status = "Updating...";
        DesktopData.refresh("ai.usage");
    }
    function receiveUsage() {
        if (!opened || !snapshot) return;
        const received = snapshot;
        menu.updateContent(function() {
            if (!menu.opened) return;
            if (received.data.providers) menu.applySnapshot("usage", received.data);
            menu.freshReceived = received.status === "ready" && !received.inFlight;
            menu.status = received.inFlight ? "Updating..." : received.error ? "Could not update usage. Try refreshing." :
                received.data.updated ? "Last checked " + Qt.formatDateTime(new Date(received.data.updated * 1000), "HH:mm") : "Checking usage...";
        });
    }
    onSnapshotChanged: receiveUsage()
    function resetLabel(timestamp) {
        var seconds = Math.max(0, Math.floor(timestamp - nowSeconds));
        return "Resets " + Qt.formatDateTime(new Date(timestamp * 1000), "ddd MMM dd, HH:mm") + " · " + Math.floor(seconds / 3600) + "h " + Math.floor(seconds % 3600 / 60) + "m";
    }
    Component.onDestruction: DesktopData.releaseOwner(menu)
    onOpenedChanged: {
        if (opened && !pluginAvailable) {
            opened = false;
            return;
        }
        if (opened) {
            nowSeconds = Date.now() / 1000;
            contentViewport.contentY = 0;
            freshReceived = false;
            usageToken = DesktopData.observe("ai.usage", menu);
            receiveUsage();
        } else {
            DesktopData.releaseOwner(menu);
            usageToken = "";
        }
    }
    Item {
        anchors.fill: parent
        anchors.margins: 0
        Item {
            id: hero
            width: parent.width
            height: 40
            PanelHeading {
                width: parent.width - 42
                anchors.verticalCenter: parent.verticalCenter
                text: Eitr.I18n.tr("AI Usage")
                foreground: menu.foreground; accent: menu.accent; rune: "wisdom"
            }
            PanelLoadingIndicator {
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                busy: menu.loading
                foreground: menu.foreground; background: menu.background
            }
        }
        Flickable {
            id: contentViewport
            anchors.top: hero.bottom
            anchors.topMargin: 16
            anchors.bottom: aiFooter.top
            anchors.bottomMargin: 16
            width: parent.width
            contentHeight: content.height
            interactive: contentHeight > height
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            Column {
                id: content
                width: parent.width
                spacing: 14
                Text {
                    visible: menu.availableProviders.length === 0
                    width: parent.width; wrapMode: Text.Wrap
                    text: menu.loading ? Eitr.I18n.tr("Detecting configured AI clients…") : Eitr.I18n.tr("No readable AI usage available. Sign in to Claude Code, Codex, or Grok, or try refreshing later.")
                    color: menu.foreground; opacity: 0.7
                    font.family: DesktopFonts.family; font.pixelSize: PanelStyle.bodySize
                }
                Repeater {
                    model: menu.shownProviders
                    Column {
                        id: section
                        required property var modelData
                        width: content.width
                        spacing: 14
                        required property int index
                        readonly property string plan: Selection.sharedPlan(modelData.accounts)
                        readonly property bool folded: menu.openedProviders.indexOf(modelData.name) === -1
                        PanelButton {
                            id: sectionHeading
                            width: parent.width
                            height: PanelStyle.selectionRowHeight
                            text: ""
                            foreground: menu.foreground
                            onClicked: menu.toggleProvider(section.modelData.name)
                            Text {
                                anchors.left: parent.left
                                anchors.leftMargin: PanelStyle.selectionInset
                                anchors.verticalCenter: parent.verticalCenter
                                width: parent.width - chevron.width - 32
                                elide: Text.ElideRight
                                textFormat: Text.StyledText
                                text: {
                                    const name = section.modelData.name === "Claude" ? Eitr.I18n.tr("Claude Code") : section.modelData.name;
                                    const escape = value => String(value).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
                                    const secondary = Qt.rgba(menu.foreground.r, menu.foreground.g, menu.foreground.b, PanelStyle.secondaryTextOpacity);
                                    return escape(name) + (section.plan ? ' <font color="' + secondary + '">· ' + escape(section.plan) + '</font>' : "");
                                }
                                color: menu.foreground
                                font.family: DesktopFonts.family
                                font.pixelSize: PanelStyle.bodySize
                            }
                            Text {
                                id: chevron
                                anchors.right: parent.right
                                anchors.rightMargin: PanelStyle.selectionInset
                                anchors.verticalCenter: parent.verticalCenter
                                text: section.folded ? "›" : "⌄"
                                color: menu.foreground
                                font.family: DesktopFonts.family
                                font.pixelSize: PanelStyle.bodySize
                            }
                        }
                        Repeater {
                            model: section.folded ? [] : (section.modelData.accounts || [])
                            Column {
                                id: accountSection
                                required property var modelData
                                width: parent.width
                                spacing: 14
                                Text {
                                    width: parent.width
                                    visible: section.modelData.accounts.length > 1
                                    text: accountSection.modelData.label + (!section.plan && accountSection.modelData.plan ? " · " + accountSection.modelData.plan : "")
                                    elide: Text.ElideRight
                                    color: menu.foreground
                                    font.family: DesktopFonts.family
                                    font.pixelSize: PanelStyle.secondarySize
                                }
                                Repeater {
                                    model: accountSection.modelData.windows || []
                                    Column {
                                        id: limit
                                        required property var modelData
                                        readonly property real used: Math.max(0, Math.min(100, Number(modelData.used)))
                                        readonly property var pace: Pace.estimate(modelData, menu.nowSeconds)
                                        readonly property string paceLabel: !pace ? "" : pace.trend === "ahead"
                                            ? Eitr.I18n.tr("Ahead of pace") : pace.trend === "behind"
                                            ? Eitr.I18n.tr("Behind pace") : Eitr.I18n.tr("On pace")
                                        width: content.width
                                        spacing: 7
                                        Item {
                                            width: parent.width; height: 17
                                            Text { text: limit.modelData.label === "5h window" ? Eitr.I18n.tr("Session") : limit.modelData.label; color: menu.foreground; font.family: DesktopFonts.family; font.pixelSize: PanelStyle.bodySize }
                                            Row {
                                                anchors.right: parent.right
                                                spacing: 6
                                                Text {
                                                    id: trend
                                                    visible: !!limit.pace
                                                    text: !limit.pace ? "" : limit.pace.trend === "ahead" ? "↗" : limit.pace.trend === "behind" ? "↘" : "→"
                                                    color: menu.foreground
                                                    font.family: DesktopFonts.family
                                                    font.pixelSize: PanelStyle.bodySize
                                                    Accessible.name: limit.paceLabel
                                                    HoverHandler { id: paceHover }
                                                    BarTooltip {
                                                        target: trend; hovered: paceHover.hovered
                                                        text: limit.paceLabel
                                                        foreground: menu.foreground; background: menu.background
                                                    }
                                                }
                                                Text { text: Eitr.I18n.tr("{percent}% used", {percent: Math.round(limit.used)}); color: menu.foreground; font.family: DesktopFonts.family; font.pixelSize: PanelStyle.secondarySize; font.features: PanelStyle.tabularFigures }
                                            }
                                        }
                                        Rectangle {
                                            width: parent.width; height: 6; radius: 3
                                            color: Qt.rgba(menu.foreground.r, menu.foreground.g, menu.foreground.b, 0.12)
                                            Rectangle { width: parent.width * limit.used / 100; height: 6; radius: 3; color: DesktopStyle.usageColor(limit.used, menu.foreground) }
                                        }
                                        // A window nobody has used yet has no reset time: its clock starts on first use.
                                        Item {
                                            visible: !!limit.modelData.reset || limit.used === 0
                                            width: parent.width
                                            height: resetTime.implicitHeight
                                            Text {
                                                id: resetTime
                                                width: projection.visible ? projection.x - 8 : parent.width
                                                elide: Text.ElideRight
                                                text: limit.modelData.reset ? menu.resetLabel(limit.modelData.reset) : Eitr.I18n.tr("Starts on first use")
                                                color: menu.foreground
                                                opacity: PanelStyle.secondaryTextOpacity
                                                font.family: DesktopFonts.family
                                                font.pixelSize: PanelStyle.captionSize
                                            }
                                            Text {
                                                id: projection
                                                anchors.right: parent.right
                                                visible: !!(limit.pace && limit.pace.minutesToFull)
                                                text: visible ? menu.fullLabel(limit.pace.minutesToFull) : ""
                                                color: menu.foreground
                                                opacity: PanelStyle.secondaryTextOpacity
                                                font.family: DesktopFonts.family
                                                font.pixelSize: PanelStyle.captionSize
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        PanelFooterLink {
            id: aiFooter
            anchors.bottom: footer.top
            anchors.bottomMargin: 8
            text: Eitr.I18n.tr("AI Assistants…")
            foreground: menu.foreground
            onClicked: menu.openSettings("assistants")
        }
        Text { id: footer; anchors.bottom: parent.bottom; width: parent.width; elide: Text.ElideRight; text: menu.status; color: menu.foreground; opacity: PanelStyle.secondaryTextOpacity; font.family: DesktopFonts.family; font.pixelSize: PanelStyle.captionSize }
    }
}
