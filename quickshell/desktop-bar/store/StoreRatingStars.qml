import ".."
import QtQuick
import Eitr as Eitr

Column {
    id: stars
    required property var catalog
    required property var item
    readonly property var ratings: catalog.ratings
    readonly property string itemKey: ratings.key(item)
    readonly property int ownVote: ratings.votes[itemKey] || 0
    readonly property bool canVote: ratings.installed(item)
    readonly property bool saving: ratings.pending === itemKey && itemKey !== ""
    readonly property bool available: ratings.ready && !ratings.pending && !catalog.busy
    spacing: 8
    visible: itemKey !== ""

    StoreLabel {
        catalog: stars.catalog
        objectName: "store-rating-summary"
        text: stars.ratings.summary(stars.item) || Eitr.I18n.tr("Not enough ratings")
    }

    Row {
        visible: stars.canVote
        spacing: 6
        Repeater {
            model: 5
            StoreActionButton {
                required property int index
                catalog: stars.catalog
                objectName: "store-rating-star-" + (index + 1)
                text: selected ? "󰓎" : "󰓒"
                icon: true
                width: 32
                selected: index < stars.ownVote
                foreground: selected ? catalog.gold : catalog.foreground
                available: stars.available
                Accessible.name: Eitr.I18n.tr("Rate %1 out of 5 stars").arg(index + 1)
                onClicked: stars.ratings.submit(stars.item, index + 1)
            }
        }
    }

    StoreActionButton {
        catalog: stars.catalog
        id: removeButton
        objectName: "store-rating-remove"
        visible: stars.canVote && stars.ownVote > 0
        width: Math.max(110, Math.ceil(labelMetrics.advanceWidth) + textInset + trailingInset + 4)
        text: Eitr.I18n.tr("Remove rating")
        available: stars.available
        TextMetrics { id: labelMetrics; text: removeButton.text; font.family: DesktopFonts.family; font.pixelSize: removeButton.textSize }
        onClicked: stars.ratings.submit(stars.item, 0)
    }

    StoreLabel {
        catalog: stars.catalog
        width: parent.width
        visible: text !== ""
        text: stars.saving ? Eitr.I18n.tr("Saving rating…") :
            stars.ratings.failedItem === stars.itemKey ? stars.ratings.error : ""
    }
}
