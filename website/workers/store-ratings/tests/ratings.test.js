import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {DatabaseSync} from "node:sqlite";
import test from "node:test";
import {vote, cron} from "../index.js";

const item = "themes/official/eitr";
const rawVoter = "ab".repeat(32);
const ip = "2001:db8::1";
const firstDay = new Date("2026-11-20T12:00:00Z");
const endpoint = "https://download.eitr.info/store/vote";

function fixture() {
    const sqlite = new DatabaseSync(":memory:");
    sqlite.exec(readFileSync(new URL("../schema.sql", import.meta.url), "utf8"));
    sqlite.prepare("INSERT INTO items VALUES (?)").run(item);
    let calls = 0;
    function prepare(sql, values = []) {
        return {
            bind(...params) { return prepare(sql, params); },
            execute() {
                calls++;
                const statement = sqlite.prepare(sql);
                if (/^SELECT/.test(sql)) return {results: statement.all(...values)};
                return {meta: statement.run(...values)};
            },
            async run() { return this.execute(); },
            async first() { calls++; return sqlite.prepare(sql).get(...values) ?? null; },
        };
    }
    const DB = {
        prepare,
        get calls() { return calls; },
        async batch(statements) {
            sqlite.exec("BEGIN");
            try {
                const result = statements.map(statement => statement.execute());
                sqlite.exec("COMMIT");
                return result;
            } catch (error) {
                sqlite.exec("ROLLBACK");
                throw error;
            }
        },
    };
    const writes = [];
    const env = {DB, RATING_SECRET: "test secret", DOWNLOADS: {
        async put(key, body, options) { writes.push({key, body: JSON.parse(body), options}); },
    }};
    return {sqlite, env, writes};
}

function request(data = {item, voter: rawVoter, stars: 5}, headers = {}) {
    return new Request(endpoint, {
        method: "POST", body: typeof data === "string" ? data : JSON.stringify(data),
        headers: {"Content-Type": "application/json", "CF-Connecting-IP": ip, ...headers},
    });
}

test("rejects invalid input and browser requests before using quota", async () => {
    const {env} = fixture();
    for (const invalid of [
        request({item, stars: 2, voter: rawVoter, extra: true}),
        request({item, stars: true, voter: rawVoter}),
        request({item: "plugins/community/../escape", stars: 5, voter: rawVoter}),
        request({item, stars: 6, voter: rawVoter}),
        request({item, stars: 5, voter: "id"}),
        request({item: item + "\n", stars: 5, voter: rawVoter}),
        request('{"item":"' + item + '","stars":5,"stars":4,"voter":"' + rawVoter + '"}'),
        request(" ".repeat(513)),
        request(undefined, {"Content-Length": "513"}),
        request(undefined, {"Content-Type": "text/plain"}),
    ]) assert.equal((await vote(invalid, env)).status, 400);
    const denied = await vote(request(undefined, {Origin: "null"}), env);
    assert.equal(denied.status, 403);
    assert.equal(denied.headers.get("Access-Control-Allow-Origin"), null);
    assert.equal(denied.headers.get("Cache-Control"), "no-store");
    assert.equal((await vote(new Request(endpoint), env)).status, 405);
    assert.equal((await vote(new Request(endpoint + "/other"), env)).status, 404);
    assert.equal((await vote(request(), {...env, RATING_SECRET: ""})).status, 503);
    assert.equal(env.DB.calls, 0);
});

test("edge limiter uses a stable hash and rejects before D1", async () => {
    const {env} = fixture();
    const keys = [];
    env.VOTE_LIMIT = {async limit({key}) { keys.push(key); return {success: false}; }};
    const first = await vote(request(), env, firstDay);
    assert.equal(first.status, 429);
    assert.equal(first.headers.get("Retry-After"), "60");
    await vote(request(), env, new Date("2026-11-21T00:00:00Z"));
    assert.match(keys[0], /^[a-f0-9]{64}$/);
    assert.equal(keys[0], keys[1]);
    assert.equal(env.DB.calls, 0);
});

test("new identities, edits, removals and UTC counters are atomic", async () => {
    const {env, sqlite} = fixture();
    const submit = (voter, stars, date = firstDay) => vote(request({item, voter, stars}), env, date);
    assert.equal((await vote(request({item: "themes/official/unknown", voter: rawVoter, stars: 4}), env, firstDay)).status, 403);
    const identities = [rawVoter, "cd".repeat(32), "ef".repeat(32), "01".repeat(32)];
    const concurrent = await Promise.all(identities.map(voterId => submit(voterId, 5)));
    assert.deepEqual(concurrent.map(result => result.status).sort(), [200, 200, 200, 429]);
    const existing = identities.filter((voterId, index) => concurrent[index].status === 200);
    assert.equal((await submit(existing[0].toUpperCase(), 2)).status, 200);
    assert.equal((await submit(existing[1], 0)).status, 200);
    assert.deepEqual({...sqlite.prepare("SELECT total,count FROM summaries WHERE item=?").get(item)}, {total: 7, count: 2});
    assert.equal(sqlite.prepare("SELECT count(*) AS size FROM voters").get().size, 3);
    assert.notEqual(sqlite.prepare("SELECT voter FROM voters").get().voter, rawVoter);
    assert.notEqual(sqlite.prepare("SELECT ip FROM ip_days").get().ip, ip);
    const changes = sqlite.prepare("SELECT version FROM publication").get().version;
    for (let count = 5; count < 30; count++) assert.equal((await submit(existing[0], 2)).status, 200);
    assert.equal(sqlite.prepare("SELECT version FROM publication").get().version, changes);
    const capped = await submit(existing[0], 4);
    assert.equal(capped.status, 429);
    assert.equal(capped.headers.get("Retry-After"), "43200");
    assert.equal((await submit(existing[0], 4, new Date("2026-11-21T00:00:00Z"))).status, 200);
    assert.equal(new Set(sqlite.prepare("SELECT ip FROM ip_days").all().map(row => row.ip)).size, 2);
});

test("voter and global cap failures leave counts and votes unchanged", async () => {
    const {env, sqlite} = fixture();
    await vote(request(), env, firstDay);
    sqlite.exec("UPDATE voter_days SET changes = 50");
    assert.equal((await vote(request({item, voter: rawVoter, stars: 1}), env, firstDay)).status, 429);
    sqlite.exec("UPDATE voter_days SET changes = 49; UPDATE global_days SET requests = 4999");
    const last = await vote(request({item, voter: rawVoter, stars: 1}), env, firstDay);
    assert.equal(last.status, 200);
    const busy = await vote(request({item, voter: "12".repeat(32), stars: 1}), env, firstDay);
    assert.equal(busy.status, 503);
    assert.equal(busy.headers.get("Retry-After"), "43200");
    assert.equal(sqlite.prepare("SELECT requests FROM ip_days").get().requests, 2);
    assert.equal(sqlite.prepare("SELECT stars FROM votes").get().stars, 1);
});

test("cron retains allowlist on malformed fetch and exports only changes", async () => {
    const {env, sqlite, writes} = fixture();
    const catalogues = {
        "index.json": {schemaVersion: 2, themes: [], plugins: [], wallpapers: [{
            id: "pack", repository: "https://example.test/wallpapers", folder: "pack", maintainer: "Example",
            license: "CC0-1.0", description: "A wallpaper pack", official: true,
        }], removed: []},
        "eitr-catalog.json": [],
        "eitr-plugins.json": {schemaVersion: 1, plugins: [{id: "notes", path: "plugins/notes"}]},
        "choice-lists.json": {lockscreen_designs: [{id: "clockwork/tape", label: "Tape", builtin: false}]},
    };
    let fetches = 0;
    let bad = true;
    const fetcher = async url => {
        fetches++;
        return Response.json(bad && url.endsWith("/index.json") ? {themes: null} : catalogues[url.split("/").pop()]);
    };
    await vote(request(), env, firstDay);
    const tick = minutes => cron(env, new Date(firstDay.getTime() + minutes * 60_000), fetcher);
    await tick(0);
    assert.equal(fetches, 4);
    assert.equal(writes[0].key, "store/ratings.json");
    assert.deepEqual(writes[0].body.items, {[item]: {count: 1}});
    await tick(10);
    assert.equal(writes.length, 1);
    assert.equal(fetches, 4);
    bad = false;
    await tick(60);
    assert.equal(fetches, 8);
    assert.ok(sqlite.prepare("SELECT item FROM items WHERE item = 'lockscreens/official/clockwork/tape'").get());
    assert.ok(sqlite.prepare("SELECT item FROM items WHERE item = 'wallpapers/community/pack'").get());
    await vote(request({item, stars: 4, voter: "cd".repeat(32)}), env, firstDay);
    await vote(request({item, stars: 4, voter: "ef".repeat(32)}), env, firstDay);
    const put = env.DOWNLOADS.put;
    env.DOWNLOADS.put = async () => { throw new Error("offline"); };
    await assert.rejects(tick(70), /offline/);
    env.DOWNLOADS.put = put;
    await Promise.all([tick(80), tick(80)]);
    assert.equal(writes.length, 2);
    assert.deepEqual(writes[1].body.items[item], {count: 3, average: 4.3});
    await tick(60 * 48);
    assert.equal(sqlite.prepare("SELECT count(*) AS size FROM ip_days").get().size, 0);
    assert.equal(sqlite.prepare("SELECT count(*) AS size FROM voters").get().size, 3);
    assert.equal(writes.length, 2);
});

test('an IPv6 connection is limited by its /64 block', async () => {
    const { clientKey } = await import('../index.js');
    assert.equal(clientKey('2001:db8:1:2:3:4:5:6'), clientKey('2001:db8:1:2::ffff'));
    assert.notEqual(clientKey('2001:db8:1:2::1'), clientKey('2001:db8:1:3::1'));
    assert.equal(clientKey('203.0.113.9'), '203.0.113.9');
});
