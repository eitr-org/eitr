import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import test from 'node:test';
import worker from '../index.js';

function database({ failure = false, stats = { total: 1234, since: '2026-10-01' } } = {}) {
  const calls = [];
  return {
    calls,
    prepare(sql) {
      calls.push(sql);
      return {
        bind(...values) {
          calls.push(values);
          return { run: async () => { if (failure) throw new Error('unavailable'); } };
        },
        first: async () => stats,
      };
    },
  };
}

for (const range of [null, 'bytes=0-', 'bytes=0-1023']) {
  test(`counts new ISO request with range ${range}`, async context => {
    const DB = database();
    const pending = [];
    const request = new Request('https://download.eitr.info/eitr-1.0.iso', {
      headers: range ? { Range: range } : {},
    });
    const origin = new Response('ISO', { status: 206, headers: { 'X-Origin': 'preserved' } });
    context.mock.method(globalThis, 'fetch', async forwarded => {
      assert.equal(forwarded, request);
      return origin;
    });
    const before = new Date().toISOString().slice(0, 10);
    assert.equal(await worker.fetch(request, { DB }, { waitUntil: promise => pending.push(promise) }), origin);
    await Promise.all(pending);
    assert.equal(pending.length, 1);
    assert.match(DB.calls[0], /ON CONFLICT\(day, file\) DO UPDATE SET count = count \+ 1/);
    assert.ok([before, new Date().toISOString().slice(0, 10)].includes(DB.calls[1][0]));
    assert.equal(DB.calls[1][1], 'eitr-1.0.iso');
  });
}

for (const [path, method, range] of [
  ['/eitr-1.iso', 'GET', 'bytes=100-'],
  ['/eitr-1.iso', 'GET', 'bytes=0-100,200-300'],
  ['/eitr-1.iso', 'GET', 'bytes=-500'],
  ['/eitr-1.iso', 'GET', 'invalid'],
  ['/eitr-1.iso', 'HEAD', null],
  ['/eitr-1.iso', 'POST', null],
  ['/repo/eitr-1.iso', 'GET', null],
  ['/repo-testing/pkg.tar.zst', 'GET', null],
  ['/repo/eitr.db', 'HEAD', null],
  ['/repo-testing/eitr-testing.db', 'POST', null],
  ['/repo/eitr.db', 'GET', 'bytes=100-'],
  ['/repo/eitr.db.sig', 'GET', null],
  ['/repo/eitr.files', 'GET', null],
  ['/repo/eitr.db.tar.zst', 'GET', null],
  ['/repo-testing/eitr.db', 'GET', null],
  ['/repo-testing/eitr-testing.db/', 'GET', null],
  ['/eitr-1.iso.sha256', 'GET', null],
]) {
  test(`does not count ${method} ${path} ${range}`, async context => {
    const DB = database();
    context.mock.method(globalThis, 'fetch', async () => new Response('origin'));
    const response = await worker.fetch(new Request(`https://download.eitr.info${path}`, {
      method, headers: range ? { Range: range } : {},
    }), { DB }, { waitUntil: () => assert.fail('unexpected write') });
    assert.equal(await response.text(), 'origin');
    assert.deepEqual(DB.calls, []);
  });
}

for (const path of ['/eitr-1.iso', '/repo/eitr.db']) {
  test(`failed or pending database never blocks ${path}`, async context => {
    context.mock.method(globalThis, 'fetch', async () => new Response('origin'));
    for (const [index, DB] of [database({ failure: true }), { prepare() { throw new Error('prepare failed'); } }, {
      prepare: () => ({ bind: () => ({ run: () => new Promise(() => {}) }) }),
    }].entries()) {
      const pending = [];
      const response = await worker.fetch(new Request(`https://download.eitr.info${path}`),
        { DB }, { waitUntil: promise => pending.push(promise) });
      assert.equal(await response.text(), 'origin');
      assert.equal(pending.length, 1);
      if (index < 2) await Promise.all(pending);
    }
  });
}

for (const stats of [{ total: 1234, since: '2026-10-01' }, { total: 0, since: null }]) {
  test(`stats returns ${stats.total}`, async context => {
    context.mock.method(globalThis, 'fetch', () => assert.fail('stats must not fetch origin'));
    const DB = database({ stats });
    const response = await worker.fetch(new Request('https://download.eitr.info/stats.json'), { DB }, {});
    assert.deepEqual(await response.json(), stats);
    assert.equal(response.headers.get('Cache-Control'), 'public, max-age=300');
    assert.equal(response.headers.get('Access-Control-Allow-Origin'), 'https://eitr.info');
    assert.match(DB.calls[0], /SUM\(count\).*MIN\(day\)/);
  });
}

test('does not count a missing ISO', async context => {
  const DB = database();
  const pending = [];
  const request = new Request('https://download.eitr.info/eitr-missing.iso');
  const origin = new Response('Not found', { status: 404 });
  context.mock.method(globalThis, 'fetch', async () => origin);
  assert.equal(await worker.fetch(request, { DB }, { waitUntil: promise => pending.push(promise) }), origin);
  assert.equal(pending.length, 0);
  assert.equal(DB.calls.length, 0);
});

test('stats answer both site addresses', async () => {
  for (const origin of ['https://eitr.info', 'https://www.eitr.info']) {
    const request = new Request('https://download.eitr.info/stats.json', { headers: { Origin: origin } });
    const response = await worker.fetch(request, { DB: database() }, { waitUntil() {} });
    assert.equal(response.headers.get('Access-Control-Allow-Origin'), origin);
  }
  const other = new Request('https://download.eitr.info/stats.json', { headers: { Origin: 'https://example.com' } });
  const response = await worker.fetch(other, { DB: database() }, { waitUntil() {} });
  assert.equal(response.headers.get('Access-Control-Allow-Origin'), 'https://eitr.info');
});

const host = 'https://download.eitr.info';
const { update_channels } = JSON.parse(readFileSync(new URL('../../../../tools/choice-lists.json', import.meta.url)));
const config = readFileSync(new URL('../wrangler.toml', import.meta.url), 'utf8');

for (const { id, repository, database: name } of update_channels) {
  const path = `/${repository}/${name}.db`;
  test(`routes and counts the published ${id} database without recording request data`, async context => {
    assert.ok(config.includes(`pattern = "download.eitr.info${path}"`));
    const request = new Request(host + path, { headers: {
      'If-None-Match': '"previous"', 'User-Agent': 'example', Cookie: 'test=value', 'CF-Connecting-IP': '192.0.2.1',
    } });
    const origin = new Response('database', { headers: { ETag: '"current"' } });
    context.mock.method(globalThis, 'fetch', async forwarded => {
      assert.equal(forwarded, request);
      return origin;
    });
    context.mock.timers.enable({ apis: ['Date'], now: new Date('2026-10-02T00:12:00Z') });
    const DB = database();
    const pending = [];
    assert.equal(await worker.fetch(request, { DB }, { waitUntil: promise => pending.push(promise) }), origin);
    assert.equal(origin.bodyUsed, false);
    assert.equal(pending.length, 1);
    await Promise.all(pending);
    assert.deepEqual(DB.calls.slice(1), [['2026-10-02', id]]);
  });
}

for (const status of [302, 404, 500]) {
  test(`passes through database status ${status} without counting`, async context => {
    const origin = new Response(null, { status });
    context.mock.method(globalThis, 'fetch', async () => origin);
    const request = new Request(host + '/repo/eitr.db');
    assert.equal(await worker.fetch(request, {}, { waitUntil: () => assert.fail('unexpected write') }), origin);
  });
}

test('schema preserves ISO totals and publishes only completed UTC days by channel', async context => {
  const sqlite = new DatabaseSync(':memory:');
  context.after(() => sqlite.close());
  const schema = readFileSync(new URL('../schema.sql', import.meta.url), 'utf8');
  sqlite.exec(schema);
  sqlite.exec("INSERT INTO downloads VALUES ('2026-10-01', 'eitr-1.iso', 42)");
  const DB = {
    prepare(sql) {
      const statement = sqlite.prepare(sql);
      return {
        first: async () => statement.get(),
        bind: (...values) => ({
          run: async () => statement.run(...values),
          all: async () => ({ results: statement.all(...values) }),
        }),
      };
    },
  };
  context.mock.timers.enable({ apis: ['Date'], now: new Date('2026-10-01T23:59:59Z') });
  context.mock.method(globalThis, 'fetch', async request => {
    assert.ok(request.url.endsWith('.db'), 'stats must not fetch origin');
    return new Response(null, { status: request.headers.has('If-None-Match') ? 304 : 200 });
  });
  async function check(path, headers) {
    const pending = [];
    const response = await worker.fetch(new Request(host + path, { headers }), { DB },
      { waitUntil: promise => pending.push(promise) });
    await Promise.all(pending);
    return response.status;
  }
  async function totals() {
    const response = await worker.fetch(new Request(host + '/stats.json?metric=updates'), { DB }, {});
    assert.equal(response.headers.get('Cache-Control'), 'public, max-age=300');
    return response.json();
  }
  assert.deepEqual(await totals(), { checks: [] });
  await check('/repo-testing/eitr-testing.db');
  await check('/repo/eitr.db');
  assert.equal(await check('/repo/eitr.db', { 'If-None-Match': '"current"' }), 304);
  sqlite.exec(schema);
  assert.deepEqual(sqlite.prepare('PRAGMA table_info(update_checks)').all().map(column => column.name),
    ['day', 'channel', 'count']);
  assert.deepEqual(await totals(), { checks: [] });
  context.mock.timers.tick(1000);
  await check('/repo/eitr.db');
  const checks = [
    { day: '2026-10-01', channel: 'stable', count: 2 },
    { day: '2026-10-01', channel: 'testing', count: 1 },
  ];
  assert.deepEqual(await totals(), { checks });
  context.mock.timers.tick(86_400_000);
  assert.deepEqual(await totals(), { checks: [...checks, { day: '2026-10-02', channel: 'stable', count: 1 }] });
  const iso = await worker.fetch(new Request(host + '/stats.json'), { DB }, {});
  assert.deepEqual(await iso.json(), { total: 42, since: '2026-10-01' });
});

const current = JSON.parse(readFileSync(new URL('../../../src/data/download.json', import.meta.url)));
for (const [path, target] of [['/eitr-latest.iso', current.url], ['/eitr-latest.iso.sha256', current.checksum_url]]) {
  for (const method of ['GET', 'HEAD']) {
    test(`${method} ${path} redirects to the current release without counting`, async context => {
      const DB = database();
      context.mock.method(globalThis, 'fetch', async () => { throw new Error('must not reach the bucket'); });
      const response = await worker.fetch(new Request(`https://download.eitr.info${path}`, { method }), { DB }, { waitUntil() { throw new Error('must not count'); } });
      assert.equal(response.status, 302);
      assert.equal(response.headers.get('Location'), target);
      assert.equal(response.headers.get('Cache-Control'), 'no-store');
      assert.equal(DB.calls.length, 0);
    });
  }
}

test('the latest addresses point at a versioned ISO', () => {
  assert.match(current.url, /^https:\/\/download\.eitr\.info\/eitr-\d+\.\d+\.\d+\.iso$/);
  assert.equal(current.checksum_url, `${current.url}.sha256`);
});
