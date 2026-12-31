import ".."
import QtQuick
import Eitr as Eitr
import "../PanelStyle.js" as PanelStyle
import "../StoreKinds.js" as StoreKinds
import "StoreSearch.js" as StoreSearch
import "StoreUpdates.js" as StoreUpdates
Item {
    property var ratings
    property var scroll
    property var detailScroll
    property var addressInput
    property var removePackagesChoice
    property var removeDataChoice
    property var searchField
    property var sidebar
    id: catalog
    property color foreground: SettingsPalette.foreground
    property color background: SettingsPalette.background
    property color accent: SettingsPalette.accent
    readonly property color surface: SettingsPalette.surface
    readonly property color raised: SettingsPalette.raised
    readonly property color muted: Qt.alpha(foreground, 0.72)
    readonly property color line: Qt.alpha(foreground, 0.12)
    readonly property color lineStrong: Qt.alpha(foreground, 0.24)
    readonly property color gold: SettingsInk.gold
    readonly property color glow: Qt.alpha(accent, 0.28)
    property bool opened: false
    property bool live: true
    property string kind: "themes"
    property var installed: []
    property var availableItems: []
    property bool indexLoaded: false
    readonly property bool communityEmpty: tab === "discover" && sourceFilter === "community" && indexLoaded && !repositoryError && !availableItems.some(item => item.kind === "community")
    property var selected: []
    readonly property var updates: checkingUpdates ? ({}) : updateCache[kind] || ({})
    property var updateCache: ({})
    property int opening: 0
    property var previews: ({})
    property var previewRequests: ({})
    property string error: ""
    property string repositoryError: ""
    property string installedError: ""
    property string progress: ""
    property bool busy: false
    property string actingId: ""
    property bool installedLoaded: false
    property bool reviewing: false
    property var detail: null
    property int detailGeneration: 0
    property int wallpaperIndex: -1
    property var artwork: ({})
    property var artworkRequests: ({})
    property string detailError: ""
    readonly property var detailItem: detail ? Object.assign({}, detail, installed.find(item => item.id === detail.id) || {}) : ({})
    readonly property var wallpapers: detailItem.wallpapers || []
    property var nativeReview: null
    property bool nativeReviewing: false
    property bool confirmingReview: false
    property string reviewUpdating: ""
    property bool addingAddress: false
    property var gitSelected: []
    property var pluginQueue: []
    property string pluginQueueUrl: ""
    property int pluginQueueTotal: 0
    property var gitArtwork: ({})
    function gitArtworkFor(row) {
        const path = row.preview || row.icon;
        if (!live || !opened || !path || gitArtwork[row.id] !== undefined || !nativeReview) return;
        gitArtwork = Object.assign({}, gitArtwork, {[row.id]: ""});
        requestReview("artwork", {kind: kind, channel: "git", url: nativeReview.url, id: row.id, path: path}, function(failure, data) {
            if (!failure) gitArtwork = Object.assign({}, gitArtwork, {[row.id]: data.image});
        });
    }
    function toggleGitTheme(themeId) {
        gitSelected = gitSelected.includes(themeId) ? gitSelected.filter(selectedId => selectedId !== themeId) : gitSelected.concat([themeId]);
    }
    property string advice: ""
    property string reviewSourcePath: ""
    property string reviewSourceText: ""
    property int reviewSourceOffset: 0
    property int reviewSourceTotal: 0
    function loadReviewSource(path, offset) {
        reviewSourcePath = path; reviewSourceOffset = offset;
        requestReview("source", {token: nativeReview.token, path: path, offset: offset}, function(failure, data) {
            reviewSourceText = failure || data.text || ""; reviewSourceTotal = data.total || 0;
        });
    }
    property bool videoPosterOnly: false
    property var videoPlayer
    property int mediaIndex: 0
    readonly property var pluginMedia: (detailItem.preview ? [{type: "image", path: detailItem.preview, imageUrl: detailItem.preview.startsWith("file:") ? detailItem.preview : "", caption: ""}] : []).concat(detailItem.media || [])
    readonly property var currentMedia: pluginMedia[mediaIndex] || ({})
    function selectMedia(index) { mediaIndex = index; if (pluginMedia[index]) fetchArtwork(pluginMedia[index], false); }
    function resetTransient() {
        addingAddress = false; catalog.addressInput.text = ""; gitSelected = []; gitArtwork = ({});
        detail = null; reviewing = false; removing = null; managing = null; selected = []; error = ""; progress = "";
        query = ""; tone = "all"; sourceFilter = "all"; sortOrder = "name"; filterValues = ({}); cursor = -1; shown = pageSize; catalog.scroll.contentY = 0;
    }
    function discardReview() {
        if (live && ["themes", "plugins"].includes(kind)) transport("discard", {kind: kind}, function() {}, cleanupOwner);
        nativeReview = null; nativeReviewing = false; advice = ""; pluginQueue = []; pluginQueueTotal = 0; updateQueue = [];
    }
    function cancelReview() { if (confirmingReview) return; DesktopData.releaseOwner(reviewOwner); busy = false; addingAddress = false; discardReview(); forceActiveFocus(); }
    function reviewChosenPlugins() {
        pluginQueueUrl = nativeReview.url; pluginQueueTotal = gitSelected.length;
        pluginQueue = gitSelected.slice(1).map(id => ({url: pluginQueueUrl, id: id}));
        prepareReview({url: pluginQueueUrl, id: gitSelected[0]}, true);
    }
    readonly property var pendingUpdates: installed.filter(item => (updates[item.id] || 0) > 0).map(item => item.id)
    property var updateQueue: []
    function updateSelected(items) {
        if (busy || nativeReviewing || checkingUpdates || !items.length) return;
        updateQueue = items.slice();
        StoreUpdates.next(catalog);
    }
    function prepareReview(args, queued) {
        if (!args.ids && !queued) { gitSelected = []; gitArtwork = ({}); pluginQueue = []; pluginQueueTotal = 0; updateQueue = []; }
        reviewUpdating = args.updating ? args.id : "";
        nativeReviewing = true; nativeReview = null; reviewSourcePath = ""; reviewSourceText = ""; addingAddress = false; advice = ""; error = ""; busy = true;
        requestReview("prepare", args, function(failure, data) {
            if (!failure && data.bundled) { nativeReviewing = false; busy = false; catalog.act("install", {ids:[args.id]}); return; }
            if (!nativeReviewing) return;
            busy = false;
            if (!failure && data.upToDate) {
                nativeReviewing = false; nativeReview = null; forgetUpdate(args.id);
                progress = Eitr.I18n.tr("Already up to date."); forceActiveFocus(); StoreUpdates.next(catalog);
                return;
            }
            error = failure; nativeReview = failure ? null : data.review;
        });
        forceActiveFocus();
    }
    function nativeConfirm() {
        if (!nativeReview || !nativeReview.token || busy) return;
        confirmingReview = true; act("confirm", {token: nativeReview.token});
    }
    function componentsText(spec) {
        const lines = [];
        for (const componentKind of Object.keys(spec.ui || {}))
            for (const entry of spec.ui[componentKind]) {
                lines.push(componentKind + " · " + entry.title + " · " + entry.qml);
                for (const field of ["dataCommand", "dataStream"])
                    if (entry[field]) lines.push(field + " · " + [entry[field].run].concat(entry[field].arguments || []).join(" "));
            }
        for (const entry of spec.rows || []) lines.push(entry.title + " · " + [entry.run].concat(entry.arguments || []).join(" "));
        for (const event of Object.keys(spec.hooks || {})) lines.push(event + " · " + [spec.hooks[event].run].concat(spec.hooks[event].arguments || []).join(" "));
        if (spec.service) lines.push(Eitr.I18n.tr("Background service") + " · " + [spec.service.run].concat(spec.service.arguments || []).join(" "));
        for (const capability of spec.capabilities || []) lines.push(capability);
        return lines.join("\n");
    }
    function closeDetail() { detailGeneration++; detail = null; wallpaperIndex = -1; forceActiveFocus(); }
    function artworkKey(path) { return tab + ":" + detailItem.id + ":" + path; }
    function artworkFor(asset, thumbnail) {
        if (asset.imageUrl) return asset.imageUrl;
        const path = thumbnail ? asset.thumbnail : asset.path;
        return path ? artwork[artworkKey(path)] || "" : "";
    }
    function fetchArtwork(asset, thumbnail) {
        const path = thumbnail ? asset.thumbnail : asset.path;
        if (!path || asset.imageUrl || !detail || !live) return;
        const key = artworkKey(path), id = detail.id, serial = detailGeneration;
        if (artwork[key] || artworkRequests[key]) return;
        artworkRequests = Object.assign({}, artworkRequests, {[key]: true});
        request("artwork", {id: id, path: path}, function(failure, data) {
            if (!failure) {
                artwork = Object.assign({}, artwork, {[key]: data.image});
                if (!thumbnail && data.size && detail && detailGeneration === serial)
                    detail = Object.assign({}, detail, {wallpapers: wallpapers.map(wallpaper => wallpaper.path === path ? Object.assign({}, wallpaper, {size: data.size}) : wallpaper)});
            }
            else { artworkRequests = Object.assign({}, artworkRequests, {[key]: false}); if (detail && detail.id === id) detailError = failure; }
        });
    }
    function showWallpaper(index) {
        wallpaperIndex = index; detailError = ""; catalog.detailScroll.contentY = 0;
        if (index >= 0 && index < wallpapers.length) fetchArtwork(wallpapers[index], false);
    }
    function openDetail(item) {
        if (item.storeKind && item.storeKind !== kind) kind = item.storeKind;
        const serial = ++detailGeneration;
        detail = item; mediaIndex = 0; wallpaperIndex = -1; detailError = ""; catalog.detailScroll.contentY = 0;
        if (channelFor(item) === "community" && !isInstalled(item) && live) {
            request("detail", {id: item.id}, function(failure, data) {
                if (!detail || detailGeneration !== serial) return;
                detailError = failure;
                if (!failure) {
                    detail = Object.assign({}, item, data.item);
                    for (const asset of wallpapers) fetchArtwork(asset, true);
                    if (data.item.preview) preview(detail, true);
                }
            });
        }
        if (kind === "plugins" && pluginMedia.length) selectMedia(0);
        for (const asset of wallpapers) fetchArtwork(asset, true);
        sidebarFocus = false; forceActiveFocus();
    }
    property var reviewIds: null
    function reviewDetail() { if (!capabilities.useOnClick) { prepareReview({id: detail.id, updating: isInstalled(detailItem)}); return; } reviewIds = [detail.id]; reviewing = true; forceActiveFocus(); }
    property var removing: null
    property var managing: null
    property int generation: 0
    property var transport: function(name, args, callback, owner) { return DesktopData.queryCatalog(name, args, owner || catalog, callback); }
    Item { id: updateOwner }
    Item { id: cleanupOwner }
    Item { id: reviewOwner }
    signal closeRequested()
    signal leaveUpdates()
    readonly property var more: availableItems.filter(item => !installed.some(local => local.id === item.id))
    property string tab: "discover"
    property string query: ""
    readonly property bool getMore: previousTab === "discover"
    property bool sidebarFocus: true
    readonly property bool compact: width < 760
    readonly property int sidebarWidth: Math.min(260, width * 0.31) + PanelStyle.padding * 3
    readonly property var kinds: StoreKinds.kinds
    readonly property var definition: kinds.find(entry => entry.id === kind) || kinds[0]
    readonly property var capabilities: definition.capabilities
    property string sourceFilter: "all"
    readonly property bool checkingUpdates: (live && !updateCheck.date) || updateCheck.pending > 0
        || (live && StoreUpdates.waitingForInstalled(store, updateCache))
    readonly property string updateCheckError: updateCheck.error || (updateCheck.incomplete
        || StoreUpdates.installedLookupFailed(store, updateCache) ? Eitr.I18n.tr("Update check failed") : "")
    readonly property var updateItems: checkingUpdates ? [] : StoreUpdates.items(store, kinds, updateCache)
    readonly property var navigation: [
        {id: "discover", title: Eitr.I18n.tr("Discover"), rune: "ᚱ"},
        {id: "installed", title: Eitr.I18n.tr("Installed"), rune: "ᛟ"}
    ]
    readonly property int navigationIndex: Math.max(0, navigation.findIndex(row => row.id === tab))
    property string previousTab: "discover"
    readonly property var currentPage: navigation.find(row => row.id === previousTab) || navigation[0]
    function navigate(index) {
        tab = navigation[Math.max(0, Math.min(navigation.length - 1, index))].id;
        cursor = -1; catalog.scroll.contentY = 0;
        sidebarFocus = true; forceActiveFocus();
    }
    property var filterValues: ({})
    function filterValue(group) { return group.id === "sort" ? sortOrder : group.id === "source" ? sourceFilter : group.id === "tone" ? tone : filterValues[kind + ":" + group.id] || (group.multiple ? [] : "all"); }
    function chooseFilter(group, value) {
        if (group.id === "sort") sortOrder = value;
        else if (group.id === "source") sourceFilter = value;
        else if (group.id === "tone") tone = value;
        else {
            const current = filterValue(group);
            const next = group.multiple ? current.includes(value) ? current.filter(entry => entry !== value) : current.concat([value]) : value;
            filterValues = Object.assign({}, filterValues, {[kind + ":" + group.id]: next});
        }
        cursor = -1; shown = pageSize; catalog.scroll.contentY = 0;
    }
    property string sortOrder: "name"
    readonly property var filterGroups: [{id: "sort", label: Eitr.I18n.tr("Sort"), multiple: false, options: [{id: "name", label: Eitr.I18n.tr("Name A–Z")}, {id: "name-descending", label: Eitr.I18n.tr("Name Z–A")}, {id: "creation-date", label: Eitr.I18n.tr("Creation date")}]}, {id: "source", label: Eitr.I18n.tr("Source"), multiple: false, options: [{id: "all", label: Eitr.I18n.tr("All")}, {id: "official", label: Eitr.I18n.tr("Official")}, {id: "community", label: Eitr.I18n.tr("Community")}]}].concat(definition.filters)
    readonly property bool filtersActive: sourceFilter !== "all" || definition.filters.some(group => group.multiple ? filterValue(group).length > 0 : filterValue(group) !== "all")
    property string tone: "all"
    property int cursor: -1
    readonly property int pageSize: 24
    property int shown: pageSize
    onCursorChanged: if (cursor >= shown - columns) shown = Math.ceil((cursor + columns + 1) / pageSize) * pageSize
    readonly property int columns: Math.max(1, Math.min(4, Math.floor((width - sidebarWidth - 48) / 230)))
    function filtered(items) { return items.filter(item => StoreSearch.matches(item, query) && StoreSearch.filters(item, kinds.find(entry => entry.id === (item.storeKind || kind)), sourceFilter, tone, filterValues)); }
    readonly property var locals: StoreSearch.sorted(filtered(installed.concat(otherResults(false))), sortOrder)
    readonly property var discoveries: StoreSearch.sorted(filtered(availableItems.map(item => StoreSearch.mergeInstalled(item, installed)).concat(otherResults(true))), sortOrder)
    function otherResults(discover) {
        return query.trim() ? StoreSearch.otherResults(kinds, kind, store, discover) : [];
    }
    readonly property var navigable: getMore ? discoveries : locals
    readonly property bool searchLoading: !!query.trim() && Object.keys(store).some(key =>
        store[key].pending && (key.endsWith(":installed") !== getMore))
    function toggle(item) {
        if (item.storeKind && item.storeKind !== kind) kind = item.storeKind;
        if (!capabilities.useOnClick || capabilities.needsAdministrator || busy || isInstalled(item)) return;
        selected = selected.includes(item.id) ? selected.filter(themeId => themeId !== item.id) : selected.concat([item.id]);
    }
    function isInstalled(item) { return (item.storeKind && item.storeKind !== kind ? (store[item.storeKind + ":installed"] || {}).items || [] : installed).some(local => local.id === item.id); }
    function activate(item, local) {
        if (item.storeKind && item.storeKind !== kind) kind = item.storeKind;
        if (busy) return;
        if (getMore) openDetail(item);
        // Installed Store items open the same details as Discover, with Apply and the rating;
        // pictures that are not Store items (own or theme wallpapers) are used on click.
        else if (local && capabilities.useOnClick && ratings.key(item) !== "") openDetail(item);
        else if (local && capabilities.useOnClick && !item.current) act("apply", {id: item.id});
        else if (local && kind === "plugins") managing = item;
        else if (!local) toggle(item);
        sidebarFocus = false; forceActiveFocus();
    }
    function channelFor(item) { return item.channel || (item.kind === "community" ? "community" : "official"); }
    function previewKey(item) { return (item.storeKind || kind) + ":" + channelFor(item) + ":" + item.id; }
    function imageFor(item) { return item.previewUrl || ((item.storeKind || kind) === "plugins" && isInstalled(item) ? item.preview || item.icon : "") || previews[previewKey(item)] || previews[item.id] || ""; }
    readonly property var chosen: more.filter(item => (reviewIds || selected).includes(item.id)).map(item => reviewIds && detail && detail.id === item.id ? Object.assign({}, item, detail) : item)
    readonly property real totalSize: chosen.some(item => !item.size) ? 0 : chosen.reduce((total, item) => total + item.size, 0)
    function sizeText(bytes) { if (!bytes) return Eitr.I18n.tr("Size unavailable"); return bytes < 1048576 ? Math.ceil(bytes / 1024) + " KiB" : bytes < 1073741824 ? (bytes / 1048576).toFixed(1) + " MiB" : (bytes / 1073741824).toFixed(1) + " GiB"; }
    function badge(item) {
        return ({builtin: getMore ? Eitr.I18n.tr("Official") : Eitr.I18n.tr("Built in"), official: Eitr.I18n.tr("Official"), community: Eitr.I18n.tr("Community"), "third-party": Eitr.I18n.tr("Third-party"), own: Eitr.I18n.tr("Yours")})[item.kind] || Eitr.I18n.tr("Official");
    }
    function localizedItem(item) {
        return item.builtin && item.id === "ai-usage" ? Object.assign({}, item, {name: Eitr.I18n.tr("AI Usage"), description: Eitr.I18n.tr("Track AI assistant usage limits and reset times.")}) : item.builtin && item.id === "hardware" ? Object.assign({}, item, {name: Eitr.I18n.tr("Hardware"), description: Eitr.I18n.tr("Live CPU, GPU, RAM, storage and network usage on your desktop")}) : item;
    }
    function request(name, args, callback, owner) {
        const current = generation;
        transport(name, Object.assign({kind: kind, channel: detail ? channelFor(detail) : "official"}, args), function(failure, data) {
            if (!opened || current !== generation) return;
            callback(failure || data.error || "", data);
        }, owner);
    }
    function requestReview(name, args, callback) { request(name, args, callback, reviewOwner); }
    property var store: ({})
    property var communityWaiters: []
    property bool communityReady: false
    function withCommunitySnapshot(task) {
        if (communityReady) { task(); return; }
        communityWaiters.push(task);
        if (communityWaiters.length !== 1) return;
        request("refresh-community", {kind: "themes"}, () => {
            // Cached community listings can still be used when the refresh is offline.
            communityReady = true;
            const tasks = communityWaiters;
            communityWaiters = [];
            for (const waiting of tasks) waiting();
        });
    }
    function fetch(catalogKind, source) {
        const key = catalogKind + ":" + source;
        store = Object.assign({}, store, {[key]: Object.assign({}, store[key] || {items: []}, {pending: true, error: ""})});
        sync();
        const args = {kind: catalogKind, channel: source};
        const update = (failure, data, pending) => {
            const items = failure ? store[key].items : (data.items || []).map(item => Object.assign({}, localizedItem(item), source === "installed" ? {} : {kind: item.kind === "builtin" ? "builtin" : item.kind === "community" ? "community" : "official", channel: source}));
            store = Object.assign({}, store, {[key]: {items, error: failure, pending, loaded: !pending && !failure}});
            sync();
        };
        const refresh = () => request(source === "installed" ? "installed" : "index", args, (failure, data) => {
            update(failure, data, false);
            // The Discover refresh may have populated dates after Installed was read.
            const local = store[catalogKind + ":installed"];
            if (source !== "installed" && !failure && local && (data.items || []).some(item =>
                    item.createdAt && local.items.some(row => row.id === item.id && !row.createdAt))) fetch(catalogKind, "installed");
        });
        const queueRefresh = task => {
            if (source !== "community") { task(); return; }
            args.communitySnapshot = true;
            withCommunitySnapshot(task);
        };
        if (catalogKind === "themes" && source !== "installed" && !store[key].items.length) {
            request("cached-index", args, function(failure, data) {
                if (!failure && data.items && data.items.length) update("", data, true);
                queueRefresh(refresh);
            });
        } else queueRefresh(refresh);
    }
    function sync() {
        const local = store[kind + ":installed"] || {items: []};
        // Read the kind's own entry: onKindChanged can run before the definition binding updates.
        const current = kinds.find(entry => entry.id === kind) || kinds[0];
        const indexes = current.sources.map(source => store[kind + ":" + source] || {items: []});
        const merged = StoreSearch.mergeIndexes(indexes);
        const index = {items: merged, loaded: indexes.every(entry => entry.loaded), error: indexes.map(entry => entry.error || "").filter(value => value).join("\n")};
        installed = local.items; installedError = local.error || ""; installedLoaded = !!local.loaded;
        indexLoaded = !!index.loaded; availableItems = index.items; repositoryError = index.error || "";
    }
    function refreshInstalled() { fetch(kind, "installed"); }
    function refreshIndex() { if (tab !== "installed") for (const source of definition.sources) fetch(kind, source); }
    function load() {
        generation++;
        store = ({}); installed = []; availableItems = []; installedLoaded = false; indexLoaded = false; selected = []; previews = ({}); previewRequests = ({});
        detail = null; reviewIds = null; artwork = ({}); artworkRequests = ({}); reviewing = false; removing = null; busy = false; error = ""; repositoryError = ""; installedError = ""; progress = "";
        if (!live || !opened) return;
        communityReady = false; communityWaiters = [];
        ensureVisible();
    }
    function ensureCatalog(catalogKind, discover) {
        if (!store[catalogKind + ":installed"]) fetch(catalogKind, "installed");
        if (discover) for (const source of kinds.find(entry => entry.id === catalogKind).sources)
            if (!store[catalogKind + ":" + source]) fetch(catalogKind, source);
    }
    function ensureVisible() {
        if (!live || !opened || tab === "updates") return;
        ensureCatalog(kind, tab === "discover");
        if (query.trim()) for (const entry of kinds)
            if (entry.id !== kind) ensureCatalog(entry.id, tab === "discover");
    }
    onUpdateCacheChanged: {
        if (!live || !opened) return;
        for (const catalogKind of Object.keys(updateCache))
            if (Object.values(updateCache[catalogKind]).some(count => count > 0))
                ensureCatalog(catalogKind, false);
    }
    function switchView() {
        detail = null; cursor = -1; catalog.scroll.contentY = 0; shown = pageSize; selected = []; error = ""; progress = "";
        if (live && opened) { ensureVisible(); sync(); }
    }
    property var updateCheck: ({pending: 0, date: null, error: ""})
    function checkUpdates() { StoreUpdates.check(catalog, updateOwner); }
    function forgetUpdate(id) {
        const remaining = Object.assign({}, updateCache[kind] || {});
        delete remaining[id];
        updateCache = Object.assign({}, updateCache, {[kind]: remaining});
    }
    function act(name, args, done) {
        if (busy) return;
        busy = true; error = ""; actingId = args.id || (args.ids && args.ids.length === 1 ? args.ids[0] : "");
        progress = Eitr.I18n.tr("Applying changes…");
        request(name, args, function(failure, data) {
            busy = false; actingId = ""; confirmingReview = false; progress = ""; error = failure;
            if (name === "confirm" && failure) nativeReview = null;
            if (!failure) { nativeReview = null; nativeReviewing = false; if (tab !== "updates") selected = []; reviewing = false; reviewIds = null; removing = null; }
            if (!failure && name === "update") forgetUpdate(args.id);
            if (!failure && name === "confirm" && reviewUpdating) { forgetUpdate(reviewUpdating); reviewUpdating = ""; }
            refreshInstalled();
            if (!failure && name === "confirm" && pluginQueue.length) {
                const next = pluginQueue[0];
                pluginQueue = pluginQueue.slice(1);
                prepareReview(next, true);
            }
            if (!failure && name === "confirm" && updateQueue.length) StoreUpdates.next(catalog);
            if (failure) updateQueue = [];
            if (!failure && done) done();
        });
    }
    function preview(item, includeCommunity) {
        const itemKind = item.storeKind || kind;
        const key = previewKey(item);
        const previous = previewRequests[key] || {attempts: 0, pending: false};
        if (itemKind === "lockscreens" || itemKind === "wallpapers" || item.previewUrl || !live || !opened
                || previews[key] || previous.pending || previous.attempts >= 3) return;
        if (itemKind === "themes" && (!item.preview || (channelFor(item) === "community" && !includeCommunity))) return;
        if (itemKind === "plugins" && !item.preview && !item.icon) return;
        const attempts = previous.attempts + 1;
        previewRequests = Object.assign({}, previewRequests, {[key]: {attempts, pending: true}});
        request(itemKind === "themes" ? "artwork" : "preview", itemKind === "themes" ? {kind: itemKind, id: item.id, path: item.preview, channel: channelFor(item)} : {kind: itemKind, id: item.id, channel: channelFor(item)}, function(failure, data) {
            if (!failure && data.image) previews = Object.assign({}, previews, {[key]: data.image});
            previewRequests = Object.assign({}, previewRequests, {[key]: {attempts, pending: false}});
        });
    }
    function cancelSheet() { if (!busy) { reviewing = false; reviewIds = null; removing = null; forceActiveFocus(); } }
    function confirm() {
        if (busy) return;
        if (reviewing) {
            const groups = [];
            for (const item of chosen) {
                const channel = channelFor(item);
                let group = groups.find(entry => entry.channel === channel);
                if (!group) { group = {channel: channel, ids: []}; groups.push(group); }
                group.ids.push(item.id);
            }
            function next(index) { if (index < groups.length) act("install", groups[index], () => next(index + 1)); }
            next(0);
        }
        else if (removing) act("remove", {id: removing.id, removePackages: catalog.removePackagesChoice.checked ? removing.removablePackages || [] : [], removeData: catalog.removeDataChoice.checked && (removing.dataSize || 0) > 0});
    }
    onTabChanged: {
        if (tab === "updates") return;
        if (tab === previousTab) ensureVisible();
        else { previousTab = tab; switchView(); }
    }
    onKindChanged: if (tab === "updates") sync(); else switchView()
    onToneChanged: { shown = pageSize; catalog.scroll.contentY = 0; }
    onQueryChanged: { shown = pageSize; cursor = -1; catalog.scroll.contentY = 0; ensureVisible(); }
    function releaseOwners() { DesktopData.releaseOwner(catalog); DesktopData.releaseOwner(reviewOwner); DesktopData.releaseOwner(updateOwner); }
    onOpenedChanged: {
        if (opened) { opening++; updateCheck = {pending: 0, date: null, error: ""}; updateCache = ({}); load(); ratings?.open(); if (live) checkUpdates(); forceActiveFocus(); }
        else { ratings?.close(); resetTransient(); discardReview(); mediaIndex = -1; generation++; releaseOwners(); busy = false; }
    }
    Component.onDestruction: releaseOwners()
}
