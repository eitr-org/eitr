import ".."
import QtQuick
import Eitr as Eitr

StoreSheet {
    id: root
    property alias removePackagesChoice: packagesChoice.choice
    property alias removeDataChoice: dataChoice.choice
    readonly property var plugin: catalog.kind === "plugins" ? catalog.removing : null
    visible: catalog.removing !== null
    heading: Eitr.I18n.tr("Remove %1?").arg(catalog.removing ? catalog.removing.name : "")
    description: catalog.kind === "lockscreens" ? Eitr.I18n.tr("Your own lockscreens using this design are hidden until you reinstall it.") : catalog.kind === "plugins" ? Eitr.I18n.tr("The plugin and its files are deleted from this computer.") : catalog.kind === "wallpapers" ? Eitr.I18n.tr("Only this pack’s wallpaper files are deleted.") : Eitr.I18n.tr("The theme is deleted from this computer.")
    confirmText: Eitr.I18n.tr("Remove")

    // An unticked switch beside its question; both start off each time the sheet opens.
    component Choice: Row {
        property alias choice: toggle
        property alias text: label.text
        width: parent.width; spacing: 10
        onVisibleChanged: toggle.checked = false
        PanelSwitch { id: toggle; anchors.verticalCenter: parent.verticalCenter; foreground: root.catalog.foreground; accent: root.catalog.accent; checked: false }
        StoreLabel {
            id: label
            catalog: root.catalog
            width: parent.width - toggle.width - parent.spacing; anchors.verticalCenter: parent.verticalCenter; wrapMode: Text.WordWrap
            MouseArea { anchors.fill: parent; onClicked: toggle.checked = !toggle.checked }
        }
    }
    Choice {
        id: dataChoice
        visible: !!root.plugin && (root.plugin.dataSize || 0) > 0
        text: Eitr.I18n.tr("Also delete its saved data ({size}), such as downloaded models?").replace("{size}", root.plugin ? root.catalog.sizeText(root.plugin.dataSize) : "")
    }
    Choice {
        id: packagesChoice
        visible: !!root.plugin && (root.plugin.removablePackages || []).length > 0
        text: Eitr.I18n.tr("Remove unused plugin-installed packages: {packages}?").replace("{packages}", root.plugin ? (root.plugin.removablePackages || []).join(", ") : "")
    }
    StoreLabel { catalog: root.catalog; visible: text !== ""; text: root.catalog.busy ? root.catalog.progress : root.catalog.error; width: parent.width }
}
