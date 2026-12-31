import ".."
import QtQuick
import Eitr as Eitr

Flow {
    property color themeBackground: background
    property color themeForeground: foreground
    property color themeAccent: accent
    property color background: "#20242c"
    property color accent: foreground
    property color muted: Qt.alpha(foreground, 0.72)
    property color line: Qt.alpha(foreground, 0.15)
    property color surface: Qt.alpha(foreground, 0.04)
    property color raised: Qt.alpha(foreground, 0.08)
    property color gold: foreground
    property color foreground: "#eeeeee"
    id: control
    property bool carved: false
    property string kind: "layout"
    property var choices: []
    property string current: ""
    property string edge: "top"
    property string appearance: "solid"
    property bool available: true
    property bool compact: false
    // Pictures alone (the bar's workspace popup): no name under them, so the cards are short;
    // the outline marks the current choice and screen readers still hear the name.
    property bool showLabels: true
    property var workspaceNumbers: Array.from({length: DesktopStyle.workspaceAlwaysShow}, (unused, index) => index + 1)
    readonly property bool barPictures: ["layout", "position", "appearance"].indexOf(kind) !== -1
    readonly property bool aboutPictures: kind === "about-logo"
    readonly property bool mediaCards: kind === "media" && compact
    readonly property bool smallCards: compact && !barPictures
    signal chosen(string value)
    // A small eye button on each card asks to preview that choice without choosing it.
    property bool previewable: false
    signal previewRequested(string value)
    width: parent ? parent.width : 600
    spacing: 8
    Repeater {
        model: control.choices
        Rectangle {
            id: card
            required property var modelData
            readonly property string value: String(modelData.id ?? modelData.value ?? modelData.key ?? modelData)
            readonly property bool selected: value === control.current
            width: Math.floor((control.width - 8 * (columns - 1)) / columns)
            readonly property int columns: control.mediaCards ? (control.width >= 440 ? 4 : 2) : control.aboutPictures ? Math.max(1, Math.min(2, Math.floor((control.width + 8) / 190))) : control.barPictures ? Math.max(1, Math.min(3, Math.floor((control.width + 8) / 210))) : control.smallCards ? Math.max(1, Math.min(control.choices.length, Math.floor((control.width + 8) / 110))) : Math.max(1, Math.floor((control.width + 8) / 190))
            height: control.mediaCards ? 68 : control.aboutPictures ? 240 : !control.showLabels ? 52 : control.barPictures ? (detail.visible ? 220 : 200) : control.smallCards ? 108 : detail.visible ? 138 : 118
            radius: DesktopStyle.radius(6)
            color: pointer.containsMouse ? control.raised : control.surface
            border.width: selected || activeFocus ? 2 : 1
            border.color: selected || activeFocus ? control.gold : control.line
            activeFocusOnTab: true
            enabled: control.available
            Accessible.role: Accessible.RadioButton
            Accessible.name: label.text + (detail.visible ? ". " + detail.text : "")
            Accessible.checked: selected
            Keys.onReturnPressed: control.chosen(value)
            Keys.onSpacePressed: control.chosen(value)
            Loader {
                x: 8; y: 8; width: parent.width - 16; height: control.mediaCards ? 26 : control.aboutPictures ? 196 : !control.showLabels ? 36 : control.barPictures ? 156 : control.smallCards ? 58 : 74
                sourceComponent: control.kind === "about-logo" ? aboutPicture : control.kind === "workspace" ? workspacePicture : control.kind === "layout" ? layoutPicture : control.kind === "position" ? positionPicture : control.kind === "appearance" ? appearancePicture : control.kind === "media" ? mediaPicture : control.kind === "gaps" ? gapsPicture : control.kind === "corners" ? cornersPicture : control.kind === "lockscreen" ? lockPicture : palettePicture
                Component { id: aboutPicture; AboutLogoPreview { value: card.value; foreground: control.themeAccent; background: control.themeBackground } }
                Component { id: workspacePicture; Item {
                    Row { anchors.centerIn: parent; spacing: 4
                        Repeater { model: control.workspaceNumbers
                            WorkspaceMarker { required property int index; required property var modelData; style: card.value; label: String(modelData); active: index === Math.min(1, control.workspaceNumbers.length - 1); width: Math.min(23, (card.width - 32 - 4 * (control.workspaceNumbers.length - 1)) / control.workspaceNumbers.length); foreground: control.foreground; accent: control.accent; selectedForeground: control.background }
                        }
                    }
                } }
                Component { id: layoutPicture; BarPreview { foreground: control.foreground; background: control.background; accent: control.accent; gold: control.gold; layout: card.value; edge: control.edge; appearance: control.appearance } }
                Component { id: positionPicture; PositionPreview { foreground: control.foreground; background: control.background; accent: control.accent; gold: control.gold; value: card.value } }
                Component { id: appearancePicture; AppearancePreview { foreground: control.foreground; background: control.background; accent: control.accent; gold: control.gold; value: card.value; edge: control.edge } }
                Component { id: mediaPicture; MediaPreview { foreground: control.foreground; background: control.background; gold: control.gold; value: card.value } }
                Component { id: gapsPicture; GapsPreview { foreground: control.foreground; background: control.background; accent: control.accent; gold: control.gold; choice: card.modelData } }
                Component { id: cornersPicture; CornersPreview { foreground: control.foreground; background: control.background; accent: control.accent; gold: control.gold; value: card.value } }
                Component { id: lockPicture; LockscreenPreview { foreground: control.foreground; background: control.background; accent: control.accent; gold: control.gold; value: card.value } }
                Component { id: palettePicture; PalettePreview { themeBackground: control.themeBackground; themeForeground: control.themeForeground; themeAccent: control.themeAccent; foreground: control.foreground; background: control.background; accent: control.accent; gold: control.gold; value: card.value } }
            }
            Text {
                id: label
                visible: control.showLabels
                x: 10; y: control.mediaCards ? 40 : control.aboutPictures ? 213 : control.barPictures ? 173 : control.smallCards ? 73 : 91; width: parent.width - 30
                text: Eitr.I18n.tr(String(card.modelData.label ?? card.modelData.name ?? card.modelData))
                color: card.selected ? control.gold : control.foreground
                font.family: control.carved ? SiteStyle.carved : DesktopFonts.family; font.pixelSize: control.carved ? 11 : 13
                elide: Text.ElideRight
            }
            Text { anchors.right: parent.right; anchors.rightMargin: 9; y: label.y - 1; visible: card.selected && control.showLabels; text: "✓"; color: control.gold }
            Text {
                id: detail
                x: 10; y: control.barPictures ? 196 : 112; width: parent.width - 20
                visible: control.showLabels && !control.smallCards && !!card.modelData.description
                text: Eitr.I18n.tr(card.modelData.description || "")
                color: control.muted
                font.family: DesktopFonts.family; font.pixelSize: 10
                elide: Text.ElideRight
            }
            MouseArea { id: pointer; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: { card.forceActiveFocus(); control.chosen(card.value); } }
            Rectangle {
                // Keeps the eye readable over light and dark pictures.
                visible: control.previewable
                anchors.fill: previewButton
                radius: DesktopStyle.radius(6)
                color: Qt.alpha(control.background, 0.75)
            }
            PanelButton {
                id: previewButton
                objectName: "preview-" + card.value
                visible: control.previewable
                anchors.right: parent.right; anchors.top: parent.top; anchors.margins: 12
                width: 24; height: 24; icon: true; iconSize: 13
                foreground: control.foreground
                text: "\uf06e"
                Accessible.name: Eitr.I18n.tr("Preview %1").arg(label.text)
                onClicked: control.previewRequested(card.value)
                HoverHandler { id: previewHover }
                BarTooltip { target: previewButton; hovered: previewHover.hovered; text: Eitr.I18n.tr("Preview"); foreground: control.foreground; background: control.raised }
            }
        }
    }
}
