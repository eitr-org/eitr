import { catalogueItems, readJson, validItem } from "./catalogues.js";

const encoder = new TextEncoder();
const dayMs = 86_400_000;
const exportKey = "store/ratings.json";
const unavailable = "Ratings are temporarily unavailable.";

function reply(status, error, headers) {
    return Response.json(error ? {error} : {}, {
        status, headers: {"Cache-Control": "no-store", ...headers},
    });
}

function day(now) {
    return now.toISOString().slice(0, 10);
}

async function hash(key, domain, value) {
    const digest = await crypto.subtle.sign("HMAC", key, encoder.encode(domain + "\0" + value));
    return Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, "0")).join("");
}

// Limits count an IPv6 address by its /64, the block one connection usually controls.
export function clientKey(ip) {
    if (!ip.includes(":")) return ip;
    const [head, tail = ""] = ip.split("%")[0].split("::");
    const left = head ? head.split(":") : [];
    const right = tail ? tail.split(":") : [];
    const groups = ip.includes("::") ? [...left, ...Array(8 - left.length - right.length).fill("0"), ...right] : left;
    return groups.slice(0, 4).map(group => (parseInt(group, 16) || 0).toString(16)).join(":") + "::/64";
}

async function vote(request, env, now = new Date()) {
    if (new URL(request.url).pathname !== "/store/vote") return reply(404, "Unknown path.");
    if (request.method !== "POST") return reply(405, "Use POST.", {Allow: "POST"});
    const address = request.headers.get("CF-Connecting-IP");
    const ip = address ? clientKey(address) : "";
    if (request.headers.has("Origin") || !ip) return reply(403, "Voting is unavailable for this request.");
    if (request.headers.get("Content-Type")?.split(";")[0].trim().toLowerCase() !== "application/json")
        return reply(400, "Invalid vote.");
    let body;
    try {
        body = await readJson(request, 512, true);
        if (!body || Object.keys(body).length !== 3 || !validItem(body.item) ||
                typeof body.voter !== "string" || !/^[a-f0-9]{64}$/i.test(body.voter) ||
                !Number.isInteger(body.stars) || body.stars < 0 || body.stars > 5)
            throw new Error();
    } catch {
        return reply(400, "Invalid vote.");
    }
    const retry = {"Retry-After": String(Math.ceil((dayMs - now.getTime() % dayMs) / 1000))};
    try {
        if (!env.RATING_SECRET) return reply(503, unavailable);
        const secret = await crypto.subtle.importKey("raw", encoder.encode(env.RATING_SECRET),
            {name: "HMAC", hash: "SHA-256"}, false, ["sign"]);
        if (env.VOTE_LIMIT && !(await env.VOTE_LIMIT.limit({key: await hash(secret, "edge", ip)})).success)
            return reply(429, "Too many votes. Try again in a minute.", {"Retry-After": "60"});
        const today = day(now);
        const [dailyIp, voter] = await Promise.all([
            hash(secret, "ip", JSON.stringify([ip, today])),
            hash(secret, "voter", body.voter.toLowerCase()),
        ]);
        await env.DB.prepare("INSERT INTO submit_vote VALUES (?, ?, ?, ?, ?)")
            .bind(body.item, voter, body.stars, today, dailyIp).run();
        return reply(200);
    } catch (error) {
        const message = String(error);
        if (message.includes("rating_unknown")) return reply(403, "This item is unavailable for ratings.");
        if (message.includes("rating_ip") || message.includes("rating_voter"))
            return reply(429, "Daily voting limit reached.", retry);
        if (message.includes("rating_global")) return reply(503, "Daily Store voting limit reached.", retry);
        return reply(503, unavailable);
    }
}

async function publish({DB, DOWNLOADS}, now) {
    const [metadata, summary] = await DB.batch([
        DB.prepare("SELECT version, exported FROM publication WHERE id = 1"),
        DB.prepare(`SELECT summaries.item, total, count FROM items CROSS JOIN summaries USING (item)
                    WHERE (SELECT version != exported FROM publication WHERE id = 1)`),
    ]);
    const {version, exported} = metadata.results[0];
    if (version === exported) return;
    const items = Object.fromEntries(summary.results.map(({item, total, count}) => [
        item, count < 3 ? {count} : {average: Math.round(total * 10 / count) / 10, count},
    ]));
    await DOWNLOADS.put(exportKey, JSON.stringify({version: 1, generated: now.toISOString(), items}), {
        httpMetadata: {contentType: "application/json", cacheControl: "public, max-age=300"},
    });
    await DB.prepare("UPDATE publication SET exported = ? WHERE id = 1").bind(version).run();
}

async function cron(env, now = new Date(), fetcher = fetch) {
    if (!env.RATING_SECRET) throw new Error(unavailable);
    const {DB} = env;
    const time = now.getTime();
    // Longer than Cloudflare's maximum cron execution time.
    const lease = time + 20 * 60_000;
    const claimed = await DB.prepare("UPDATE publication SET lease = ? WHERE id = 1 AND lease <= ?")
        .bind(lease, time).run();
    if (!claimed.meta.changes) return;
    try {
        const refresh = await DB.prepare("UPDATE publication SET refreshed = ? WHERE id = 1 AND refreshed <= ?")
            .bind(time, time - 3_600_000).run();
        if (refresh.meta.changes) {
            // A failed source leaves the complete previous allowlist in place.
            const items = await catalogueItems(fetcher).catch(() => null);
            // A catalogue that suddenly lost most of its items is more likely broken than pruned.
            const known = (await DB.prepare("SELECT COUNT(*) AS count FROM items").first()).count;
            if (items && items.length * 2 >= known) await DB.batch([
                DB.prepare("DELETE FROM items WHERE item NOT IN (SELECT value FROM json_each(?))")
                    .bind(JSON.stringify(items)),
                DB.prepare("INSERT OR IGNORE INTO items SELECT value FROM json_each(?)")
                    .bind(JSON.stringify(items)),
            ]);
        }
        const cutoff = day(new Date(time - dayMs));
        await DB.batch(["ip_days", "voter_days", "global_days"].map(table =>
            DB.prepare(`DELETE FROM ${table} WHERE day < ?`).bind(cutoff)));
        await publish(env, now);
    } finally {
        await DB.prepare("UPDATE publication SET lease = 0 WHERE id = 1 AND lease = ?").bind(lease).run();
    }
}

export { vote, cron };
export default {
    fetch(request, env) { return vote(request, env); },
    scheduled(event, env, context) { context.waitUntil(cron(env)); },
};
