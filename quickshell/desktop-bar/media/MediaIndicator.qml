import ".."
import QtQuick
import "../AudioLevels.js" as AudioLevels

Item {
    id: indicator
    property string style: "bars"
    property string mediaSize: "medium"
    // Size changes how many bars fit, never the drawing height.
    readonly property int drawingHeight: 14
    readonly property int sizeIndex: mediaSize === "small" ? 0 : mediaSize === "large" ? 2 : 1
    readonly property int barCount: (style === "dots" ? [4, 7, 11] : [6, 10, 16])[sizeIndex]
    readonly property int linePoints: [10, 16, 26][sizeIndex]
    // Preview cards share the renderer without opening an audio subscription.
    property var sampleLevels: null
    property bool playing: false
    property bool active: true
    required property color foreground
    required property color background
    property string title: ""
    readonly property bool audioActive: !sampleLevels && active && visible && enabled && opacity > 0 && playing
    readonly property bool hasAudioFrame: audioActive && SpectrumProvider.hasFrame
    readonly property var levels: sampleLevels || audio.spectrum
    signal detailsRequested()
    signal optionsRequested()
    // Pressed and pulled 16 px to the left (the strip then shows lyrics).
    signal draggedLeft()
    width: [18, 30, 48][sizeIndex]
    height: 24

    function level(index) {
        // No invented motion: without real audio frames the indicator rests flat.
        if (!playing || (!sampleLevels && !hasAudioFrame)) return 0;
        return Math.max(0, Math.min(1, levels[index] || 0));
    }
    SpectrumConsumer {
        id: audio
        active: indicator.audioActive
        bars: indicator.style === "line" ? indicator.linePoints : indicator.barCount
        frameRate: 30
        smoothing: false
    }
    onStyleChanged: if (wave.visible) wave.requestPaint()
    onLevelsChanged: if (wave.visible) wave.requestPaint()
    onHasAudioFrameChanged: if (wave.visible && active) wave.requestPaint()
    onActiveChanged: if (wave.visible && active) wave.requestPaint()
    onPlayingChanged: if (wave.visible) wave.requestPaint()
    onForegroundChanged: if (wave.visible) wave.requestPaint()
    Item {
        anchors.centerIn: parent
        width: indicator.width
        // Paused playback draws nothing; the indicator keeps its size so neighbours stay put.
        visible: indicator.playing && (indicator.style === "bars" || indicator.style === "mirror")
        height: indicator.drawingHeight
        Repeater {
            model: parent.visible ? indicator.barCount : 0
            Item {
                id: band
                required property int index
                readonly property real amplitude: indicator.level(index)
                readonly property bool mirror: indicator.style === "mirror"
                readonly property real extent: AudioLevels.height(amplitude) * height / 14
                readonly property real halfHeight: Math.max(1, Math.round((extent - 2) / 2))
                // Snap the band boundaries so even Small leaves a gap between every pair.
                readonly property real pitch: (indicator.width + 1) / indicator.barCount
                x: Math.round(index * pitch)
                width: Math.round((index + 1) * pitch) - x - 1
                height: indicator.drawingHeight
                Rectangle {
                    width: parent.width
                    height: band.mirror ? band.halfHeight : band.extent
                    y: band.mirror ? parent.height / 2 - 1 - height : (parent.height - height) / 2
                    radius: 1
                    color: indicator.foreground
                }
                Rectangle {
                    visible: band.mirror
                    width: parent.width; height: band.halfHeight
                    y: parent.height / 2 + 1
                    radius: 1
                    color: indicator.foreground
                }
            }
        }
    }
    Canvas {
        id: wave
        anchors.centerIn: parent
        width: indicator.width
        height: indicator.drawingHeight + 2
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        visible: indicator.playing && (indicator.style === "line" || indicator.style === "dots")
        onVisibleChanged: if (visible) requestPaint()
        onPaint: {
            const context = getContext("2d");
            context.clearRect(0, 0, width, height);
            if (indicator.style === "dots") {
                const pitch = width / indicator.barCount;
                const radius = pitch * 0.38;
                context.fillStyle = indicator.foreground;
                for (let index = 0; index < indicator.barCount; index++) {
                    const y = 1 + radius + (1 - indicator.level(index)) * (indicator.drawingHeight - 2 * radius);
                    context.beginPath();
                    context.arc((index + 0.5) * pitch, y, radius, 0, Math.PI * 2);
                    context.fill();
                }
                return;
            }
            context.strokeStyle = indicator.foreground;
            context.lineWidth = 1.5;
            context.lineCap = "round";
            context.beginPath();
            let previousX = 1;
            let previousY = height / 2;
            context.moveTo(previousX, previousY);
            const points = indicator.linePoints;
            for (let index = 0; index < points; index++) {
                const nextX = 1 + index * (width - 2) / (points - 1);
                const nextY = height / 2 + (index % 2 ? 1 : -1) * indicator.level(index) * (indicator.drawingHeight / 2 - 1);
                const middleX = (previousX + nextX) / 2;
                context.bezierCurveTo(middleX, previousY, middleX, nextY, nextX, nextY);
                previousX = nextX;
                previousY = nextY;
            }
            context.stroke();
        }
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        enabled: !indicator.sampleLevels
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        acceptedButtons: Qt.LeftButton | Qt.RightButton
        property real pressX: 0
        property bool dragged: false
        onPressed: event => { pressX = event.x; dragged = false; }
        onPositionChanged: event => {
            if (!pressed || !(pressedButtons & Qt.LeftButton) || dragged || pressX - event.x < 16) return;
            dragged = true;
            indicator.draggedLeft();
        }
        onClicked: function(event) {
            if (dragged) return;
            if (event.button === Qt.RightButton)
                indicator.optionsRequested();
            else indicator.detailsRequested();
        }
    }
    BarTooltip { target: indicator; hovered: mouse.containsMouse; text: indicator.title; foreground: indicator.foreground; background: indicator.background }
}
