import ".."
pragma ComponentBehavior: Bound
import QtQuick
import Quickshell.Services.Mpris
import "../PanelStyle.js" as PanelStyle
import "../MediaModel.js" as MediaModel
import Eitr as Eitr

// The Media page's playback buttons, each named in a tooltip: shuffle, previous,
// play/pause, next, loop and lyrics.
Row {
    id: controls
    required property var player
    required property var lyricsSource
    required property bool playing
    required property bool live
    required property bool asking
    required property color foreground
    required property color accent
    required property color background
    signal askingToggled()
    spacing: 6
    Repeater {
        model: [
            {glyph: "󰒝", action: "shuffle"},
            {glyph: "󰒮", action: "previous"},
            {glyph: "", action: "togglePlaying"},
            {glyph: "󰒭", action: "next"},
            {glyph: "󰑖", action: "loop"},
            {glyph: "󰍡", action: "lyrics"}
        ]
        Rectangle {
            id: control
            required property var modelData
            readonly property bool main: modelData.action === "togglePlaying"
            readonly property var player: controls.player
            readonly property bool available: !!player && player.canControl && (
                modelData.action === "shuffle" ? player.shuffleSupported
                : modelData.action === "loop" ? player.loopSupported
                : modelData.action === "lyrics" ? !controls.live
                : modelData.action === "previous" ? player.canGoPrevious
                : modelData.action === "next" ? player.canGoNext : MediaModel.canPlayControl(player))
            readonly property bool lit: !!player && (modelData.action === "shuffle" ? player.shuffle
                : modelData.action === "loop" ? player.loopState !== MprisLoopState.None
                : modelData.action === "lyrics" ? controls.lyricsSource.online || controls.asking : false)
            width: main ? 46 : 32; height: width; radius: main ? DesktopStyle.radius(14) : width / 2
            anchors.verticalCenter: parent.verticalCenter
            color: main ? controls.accent : Qt.alpha(controls.foreground, press.containsMouse && available ? 0.12 : 0)
            opacity: available ? 1 : 0.35
            scale: press.pressed && available ? 0.9 : 1
            Behavior on scale { NumberAnimation { duration: DesktopStyle.motionDuration(140); easing.type: Easing.OutBack } }
            Text {
                anchors.centerIn: parent
                text: control.main ? MediaModel.playGlyph(control.player, controls.playing)
                    : control.modelData.action === "loop" && control.player && control.player.loopState === MprisLoopState.Track ? "󰑘" : control.modelData.glyph
                color: control.main ? PanelStyle.readableInk(controls.accent, controls.foreground, controls.background)
                    : control.lit ? controls.accent : controls.foreground
                font.family: DesktopFonts.family; font.pixelSize: control.main ? 22 : 17
            }
            BarTooltip {
                target: control; hovered: press.containsMouse
                foreground: controls.foreground; background: controls.background
                text: control.modelData.action === "shuffle" ? Eitr.I18n.tr("Shuffle")
                    : control.modelData.action === "previous" ? Eitr.I18n.tr("Previous")
                    : control.modelData.action === "next" ? Eitr.I18n.tr("Next")
                    : control.modelData.action === "loop" ? Eitr.I18n.tr("Repeat")
                    : control.modelData.action === "lyrics" ? Eitr.I18n.tr("Lyrics")
                    : controls.live ? Eitr.I18n.tr("Stop") : controls.playing ? Eitr.I18n.tr("Pause") : Eitr.I18n.tr("Play")
            }
            MouseArea {
                id: press
                anchors.fill: parent
                hoverEnabled: true; enabled: control.available; cursorShape: Qt.PointingHandCursor
                onClicked: {
                    const player = control.player;
                    if (control.modelData.action === "lyrics") {
                        if (controls.lyricsSource.online) controls.lyricsSource.setOnline(false);
                        else controls.askingToggled();
                    } else if (control.modelData.action === "shuffle") player.shuffle = !player.shuffle;
                    else if (control.modelData.action === "loop")
                        player.loopState = player.loopState === MprisLoopState.None ? MprisLoopState.Playlist
                            : player.loopState === MprisLoopState.Playlist ? MprisLoopState.Track : MprisLoopState.None;
                    else if (control.main) MediaModel.playControl(player);
                    else player[control.modelData.action]();
                }
            }
        }
    }
}
