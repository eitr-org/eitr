function glyph(snapshot, blocked) {
    if (blocked === undefined ? snapshot.blocked : blocked) return "󰤮";
    for (const device of snapshot.devices || []) {
        const connected = (device.networks || []).find(network => network.connected);
        if (!connected) continue;
        return signalGlyph(connected.strength, snapshot.backend);
    }
    return "";
}

// The bar's network icon: a connected cable wins, since Eitr routes wired traffic
// before WiFi (distro/network); otherwise the WiFi glyph from glyph().
function barGlyph(wired, wifiGlyph) {
    return wired === true ? "󰈀" : wifiGlyph;
}

// Signal bars for one network's strength; iwd and NetworkManager scale strength differently.
function signalGlyph(strength, backend) {
    const thresholds = backend === "networkmanager" ? [75, 55, 35, 15] : [100, 80, 60, 40];
    const icons = ["󰤨", "󰤥", "󰤢", "󰤟", "󰤯"];
    const index = thresholds.findIndex(threshold => Number(strength) >= threshold);
    return icons[index < 0 ? 4 : index];
}

// The connected WiFi network's name, "" when none (wired or offline).
function connectionName(snapshot) {
    for (const device of (snapshot && snapshot.devices) || []) {
        const connected = (device.networks || []).find(network => network.connected);
        if (connected) return connected.name;
    }
    return "";
}

function hasConnection(summary) {
    return summary.status === "ready" && (summary.data.wired === true
        || (summary.data.devices || []).some(device => (device.networks || []).some(network => network.connected)));
}

// Bytes per second as text, in decimal units; units holds the translated "%1 B/s" .. "%1 GB/s".
function speed(bytes, units) {
    if (typeof bytes !== "number") return "—";
    let unit = 0;
    while (bytes >= 1000 && unit < units.length - 1) { bytes /= 1000; unit++; }
    return units[unit].arg(bytes >= 100 || unit === 0 ? Math.round(bytes) : bytes.toFixed(1));
}

if (typeof module !== "undefined") module.exports = {glyph, barGlyph, signalGlyph, createOwner, connectionName, hasConnection, speed};

// The same demand and refresh state machine drives the shell and fake readers.
function createOwner(start, stop, changed) {
    const topics = {};
    for (const name of ["summary", "details", "latency"])
        topics[name] = {status: "loading", data: {}, updatedAt: 0, error: "", running: false, pending: false, cancelled: false};
    const tokens = {};
    let sequence = 0;
    function count(topic) {
        return Object.keys(tokens).filter(token => tokens[token].topic === topic).length;
    }
    function wanted(topic) { return topic === "summary" || count(topic) > 0; }
    function refresh(topic) {
        if (!wanted(topic)) return;
        const state = topics[topic];
        if (state.running) { state.pending = true; changed(); return; }
        state.running = true;
        state.cancelled = false;
        if (start(topic) === false) state.running = false;
        changed();
    }
    function finish(topic, text, code) {
        const state = topics[topic];
        if (!state.running) return;
        state.running = false;
        if (state.cancelled) {
            state.cancelled = false;
            const pending = state.pending;
            state.pending = false;
            changed();
            if (pending) refresh(topic);
            return;
        }
        try {
            const result = JSON.parse(text);
            if (result.error) {
                state.status = state.updatedAt ? "stale" : "unavailable";
                state.error = result.error;
            } else {
                if (code !== 0 || !result || typeof result !== "object"
                    || (topic !== "latency" && !Array.isArray(result.devices))
                    || (topic === "latency" && !("ping" in result))) throw new Error("Invalid network result");
                state.data = result;
                state.updatedAt = Date.now();
                state.status = "ready";
                state.error = "";
            }
        } catch (error) {
            state.status = state.updatedAt ? "stale" : "error";
            state.error = "WiFi unavailable";
        }
        const pending = state.pending;
        state.pending = false;
        changed();
        if (pending) refresh(topic);
    }
    function observe(owner, topic) {
        topic = topic || "details";
        if (topic !== "details" && topic !== "latency") throw new Error("Unknown network topic");
        const token = "network-" + (++sequence);
        tokens[token] = {owner: owner, topic: topic};
        refresh(topic);
        changed();
        return token;
    }
    function release(token) {
        if (!tokens[token]) return;
        const topic = tokens[token].topic;
        delete tokens[token];
        if (!wanted(topic)) {
            topics[topic].pending = false;
            if (topics[topic].running) {
                topics[topic].cancelled = true;
                stop(topic);
            }
        }
        changed();
    }
    function releaseOwner(owner) {
        Object.keys(tokens).filter(token => tokens[token].owner === owner).forEach(release);
    }
    return {releaseOwner: releaseOwner, topics: topics, count: count, refresh: refresh, finish: finish,
        observe: observe, release: release};
}
