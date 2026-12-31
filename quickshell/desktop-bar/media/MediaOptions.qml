import ".."
import QtQuick
import Quickshell
import Eitr as Eitr
import "../ChoiceLists.js" as ChoiceLists
import "../PanelStyle.js" as PanelStyle

ThemedPopup {
    id: menu
    required property var host
    centered: true
    readonly property int rowWidth: 304
    edgeContactWidth: rowWidth + (contentGaps[1] + contentGaps[3]) * PanelStyle.contentGapMultiplier
    implicitWidth: rowWidth + horizontalContentInset
    implicitHeight: controls.implicitHeight + verticalContentInset

    Column {
        id: controls
        width: parent.width
        spacing: 10
        PanelHeading {
            width: parent.width
            text: Eitr.I18n.tr("Media style")
            foreground: menu.foreground
            accent: menu.accent
            rune: "media"
        }
        PictureChoices {
            kind: "media"
            compact: true
            foreground: menu.foreground
            background: menu.background
            gold: menu.accent
            choices: ChoiceLists.mediaStyles
            current: menu.host.barMediaStyle
            onChosen: value => menu.host.updateBarSetting("mediaStyle", value)
        }
        Text {
            text: Eitr.I18n.tr("Width")
            color: menu.foreground
            font.family: DesktopFonts.family
            font.pixelSize: PanelStyle.bodySize
        }
        ChoiceSegmented {
            foreground: menu.foreground
            background: menu.background
            gold: menu.accent
            choices: ChoiceLists.mediaSizes
            current: menu.host.barMediaSize
            onChosen: value => menu.host.updateBarSetting("mediaSize", value)
        }
        PanelButton {
            width: parent.width
            height: PanelStyle.selectionRowHeight
            text: Eitr.I18n.tr("Music Visualizer")
            foreground: menu.foreground
            onClicked: {
                menu.dismissPopup();
                Quickshell.execDetached(["bash", Eitr.Paths.code("walker/scripts/actions/tools/music-visualizer.sh")]);
            }
        }
    }
}
