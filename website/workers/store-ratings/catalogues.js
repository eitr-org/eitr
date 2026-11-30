import licenseIds from "../../../distro/lib/spdx-license-ids.json" with {type: "json"};

const spdx = new Set(licenseIds);
const base = "https://raw.githubusercontent.com/eitr-org/";
const sources = {
    community: "eitr-store/HEAD/index.json",
    themes: "eitr-themes/HEAD/eitr-catalog.json",
    plugins: "eitr-plugins/HEAD/eitr-plugins.json",
    lockscreens: "eitr/HEAD/tools/choice-lists.json",
};
const builtins = ["themes/official/eitr", "themes/official/eitr-light",
    "plugins/official/weather", "plugins/official/hardware", "plugins/official/ai-usage"];
const kinds = {themes: ["official", "community"], plugins: ["official", "community"],
    lockscreens: ["official"], wallpapers: ["community"]};

function identifier(value) {
    return typeof value === "string" && value.length <= 64 && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(value);
}

function lockId(value) {
    return typeof value === "string" && value.length <= 129 && value.split("/").length <= 2 &&
        value.split("/").every(identifier);
}

export function validItem(value) {
    if (typeof value !== "string" || value.length > 160) return false;
    const [kind, channel, ...id] = value.split("/");
    return Object.hasOwn(kinds, kind) && kinds[kind].includes(channel) &&
        (kind === "lockscreens" ? lockId(id.join("/")) : id.length === 1 && identifier(id[0]));
}

export async function readJson(message, limit, checkLength = false) {
    const length = message.headers.get("Content-Length");
    if (length !== null && (!/^\d+$/.test(length) || Number(length) > limit)) {
        if (message.body) void message.body.cancel().catch(() => {});
        throw new Error("Invalid content length");
    }
    if (!message.body) throw new Error("Missing body");
    const reader = message.body.getReader();
    const decoder = new TextDecoder("utf-8", {fatal: true});
    let size = 0;
    let text = "";
    try {
        for (;;) {
            const {done, value} = await reader.read();
            if (done) break;
            size += value.byteLength;
            if (size > limit) throw new Error("Body exceeds limit");
            text += decoder.decode(value, {stream: true});
        }
        text += decoder.decode();
    } catch (error) {
        void reader.cancel().catch(() => {});
        throw error;
    } finally {
        reader.releaseLock();
    }
    if (checkLength && length !== null && size !== Number(length)) throw new Error("Content length mismatch");
    const value = JSON.parse(text);
    // JSON.parse collapses duplicate names. Check the names in each parsed object.
    const objects = [];
    for (const [token, member] of text.matchAll(/"(?:[^"\\]|\\.)*"\s*(:)?|[{}]/g)) {
        if (token === "{") objects.push(new Set());
        else if (token === "}") objects.pop();
        else if (member) {
            const keys = objects.at(-1);
            const key = JSON.parse(token.slice(0, -1));
            if (keys.has(key)) throw new Error("Duplicate object member");
            keys.add(key);
        }
    }
    return value;
}

function requireValid(condition) {
    if (!condition) throw new Error("Invalid Store catalogue");
}

function object(value) {
    return value !== null && typeof value === "object" && !Array.isArray(value);
}

function fields(value, required, optional = []) {
    return object(value) && required.every(key => Object.hasOwn(value, key)) &&
        Object.keys(value).every(key => required.includes(key) || optional.includes(key));
}

function string(value, limit) {
    return typeof value === "string" && value.trim().length > 0 && value.length <= limit &&
        !/[\u0000-\u001f\u007f]/.test(value);
}

function path(value, theme = true) {
    return string(value, theme ? 256 : 512) && !value.includes("\\") &&
        value.split("/").every(part => part && (theme ? !part.startsWith(".") : part !== "." && part !== ".."));
}

function repository(value) {
    if (!string(value, 4096)) return false;
    if (/^[a-z0-9_][a-z0-9_.-]*@[a-z0-9][a-z0-9.-]*:[a-z0-9_][a-z0-9_./-]*$/i.test(value))
        return !value.split(":")[1].split("/").includes("..");
    try {
        const url = new URL(value);
        return (url.protocol === "https:" && !url.username && !url.password ||
            url.protocol === "ssh:" && !url.password && !url.hostname.startsWith("-")) &&
            !!url.hostname && !url.search && !url.hash;
    } catch {
        return false;
    }
}

function list(rows, valid, id = identifier, limit = 1000) {
    requireValid(Array.isArray(rows) && rows.length <= limit);
    const seen = new Set();
    for (const row of rows) {
        requireValid(object(row) && id(row.id) && !seen.has(row.id) && valid(row));
        seen.add(row.id);
    }
    return [...seen];
}

function community(value) {
    requireValid(object(value) && [1, 2].includes(value.schemaVersion));
    const groups = value.schemaVersion === 2 ? ["themes", "plugins", "wallpapers"] : ["themes", "plugins"];
    requireValid(fields(value, ["schemaVersion", ...groups, "removed"]));
    const removed = new Set();
    requireValid(Array.isArray(value.removed) && value.removed.length <= 2000);
    for (const row of value.removed) {
        requireValid(fields(row, ["kind", "id", "reason"]) && groups.includes(row.kind) &&
            identifier(row.id) && string(row.reason, 256) && Array.isArray(value[row.kind]) &&
            !value[row.kind].some(item => item?.id === row.id));
        const key = row.kind + "/" + row.id;
        requireValid(!removed.has(key));
        removed.add(key);
    }
    return groups.flatMap(group => {
        const required = ["id", "repository", "folder", "maintainer", "license", "description"];
        if (group === "plugins") required.push("commit");
        return list(value[group], row =>
            fields(row, required, value.schemaVersion === 2 ? ["official"] : []) &&
            repository(row.repository) && path(row.folder) && string(row.maintainer, 128) &&
            typeof row.license === "string" && (spdx.has(row.license.toLowerCase()) || /^LicenseRef-[A-Za-z0-9.-]{1,64}$/.test(row.license)) &&
            string(row.description, 72) && (!Object.hasOwn(row, "official") || typeof row.official === "boolean") &&
            (group !== "plugins" || typeof row.commit === "string" && /^[0-9a-f]{40}(?:[0-9a-f]{24})?$/.test(row.commit))
        ).map(id => group + "/community/" + id);
    });
}

function size(value) {
    return Number.isSafeInteger(value) && value > 0 && value <= 128 * 1024 * 1024;
}

function disjoint(value, seen, theme = true) {
    if (!path(value, theme) || seen.some(previous =>
        value === previous || value.startsWith(previous + "/") || previous.startsWith(value + "/"))) return false;
    seen.push(value);
    return true;
}

function theme(row, folders) {
    if (!fields(row, ["id", "name", "description", "light", "folder", "size", "preview"], ["palette", "wallpapers"]) ||
        !string(row.name, 64) || !string(row.description, 72) || typeof row.light !== "boolean" ||
        !size(row.size) || !disjoint(row.folder, folders) || row.preview !== row.folder + "/preview.png") return false;
    if (Object.hasOwn(row, "palette")) {
        const keys = ["background", "foreground", "accent"];
        const full = keys.concat(Array.from({length: 16}, (_, index) => "color" + index));
        const short = keys.concat(Array.from({length: 6}, (_, index) => "color" + (index + 1)));
        if (!(fields(row.palette, full) || fields(row.palette, short)) ||
            !Object.values(row.palette).every(color => typeof color === "string" && /^#[0-9a-f]{6}$/i.test(color))) return false;
    }
    if (!Object.hasOwn(row, "wallpapers")) return true;
    const thumbnails = new Set();
    return Array.isArray(row.wallpapers) && row.wallpapers.length <= 1000 && row.wallpapers.every(asset => {
        if (!fields(asset, ["path", "thumbnail", "size"]) || !path(asset.path) || !size(asset.size)) return false;
        const name = asset.path.split("/").pop();
        if (!/\.(png|jpg)$/i.test(name) || asset.path !== row.folder + "/backgrounds/" + name ||
            asset.thumbnail !== "thumbnails/" + row.id + "/" + name.slice(0, -4) + ".jpg" ||
            thumbnails.has(asset.thumbnail)) return false;
        thumbnails.add(asset.thumbnail);
        return true;
    });
}

const parsers = {
    community,
    themes(value) {
        const folders = [];
        return list(value, row => theme(row, folders)).map(id => "themes/official/" + id);
    },
    plugins(value) {
        requireValid(fields(value, ["schemaVersion", "plugins"]) && value.schemaVersion === 1 &&
            Array.isArray(value.plugins) && value.plugins.length > 0);
        const paths = [];
        return list(value.plugins, row => fields(row, ["id", "path"]) && disjoint(row.path, paths, false), identifier, 100)
            .map(id => "plugins/official/" + id);
    },
    lockscreens(value) {
        requireValid(object(value) && Array.isArray(value.lockscreen_designs) && value.lockscreen_designs.length > 0);
        return list(value.lockscreen_designs, row =>
            fields(row, ["id", "label", "builtin"]) && string(row.label, 128) && typeof row.builtin === "boolean", lockId)
            .map(id => "lockscreens/official/" + id);
    },
};

export async function catalogueItems(fetcher) {
    const catalogues = await Promise.all(Object.entries(sources).map(async ([name, source]) => {
        const response = await fetcher(base + source, {redirect: "error", signal: AbortSignal.timeout(10_000)});
        if (!response.ok) throw new Error("Store catalogue unavailable");
        return parsers[name](await readJson(response, 1024 * 1024));
    }));
    return [...new Set([...builtins, ...catalogues.flat()])];
}
