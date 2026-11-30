import ".."
import QtQuick
import Eitr as Eitr

Item {
    required property var store
    property var summaries: ({})
    property var votes: ({})
    property bool ready: !store.live
    property bool started: false
    property string pending: ""
    property string failedItem: ""
    property string error: ""

    function channel(item) {
        if (item.channel === "official" || item.channel === "community") return item.channel;
        if (item.ratingChannel !== undefined) return item.ratingChannel;
        if (item.kind === "community") return "community";
        return item.kind === "official" || item.kind === "builtin" ? "official" : "";
    }

    function key(item) {
        const kind = item.storeKind || store.kind;
        const source = channel(item);
        return item.id && source ? kind + "/" + source + "/" + item.id : "";
    }

    function installed(item) {
        const itemKey = key(item);
        return itemKey !== "" && store.installed.some(local => key(local) === itemKey);
    }

    function summary(item) {
        const row = summaries[key(item)];
        return row && row.average !== undefined ? Eitr.I18n.tr("★ %1 (%2)").arg(row.average.toFixed(1)).arg(row.count) : "";
    }

    function load(after) {
        store.request("ratings", {kind: "themes", after: after}, (failure, data) => {
            if (!failure) {
                summaries = Object.assign({}, summaries, data.ratings || {});
                votes = Object.assign({}, votes, data.votes || {});
                if (data.next) { load(data.next); return; }
            }
            ready = true;
        });
    }

    function submit(item, stars) {
        if (pending || !ready || !installed(item)) return;
        const itemKey = key(item);
        pending = itemKey;
        failedItem = ""; error = "";
        store.request("vote", {item: itemKey, stars: stars, channel: channel(item)}, failure => {
            pending = "";
            if (failure) {
                failedItem = itemKey;
                error = failure;
                return;
            }
            const updated = Object.assign({}, votes);
            if (stars) updated[itemKey] = stars;
            else delete updated[itemKey];
            votes = updated;
        });
    }

    function open() {
        if (!store.opened || !store.live || started) return;
        started = true;
        votes = ({}); summaries = ({}); ready = false;
        load("");
    }

    function close() {
        started = false; pending = ""; failedItem = ""; error = "";
    }

    Component.onCompleted: Qt.callLater(open)
}
