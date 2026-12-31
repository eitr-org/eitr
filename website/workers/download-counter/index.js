import download from '../../src/data/download.json' with { type: 'json' };

const SITES = ['https://eitr.info', 'https://www.eitr.info'];
// Permanent addresses (for DistroWatch and other listings) that follow the current release.
const LATEST = new Map([
  ['/eitr-latest.iso', download.url],
  ['/eitr-latest.iso.sha256', download.checksum_url],
]);
const CHANNELS = new Map([
  ['/repo/eitr.db', 'stable'],
  ['/repo-testing/eitr-testing.db', 'testing'],
]);

function utcDay() {
  return new Date().toISOString().slice(0, 10);
}

function increment(env, ctx, sql, key) {
  const day = utcDay();
  ctx.waitUntil(Promise.resolve().then(() => env.DB.prepare(sql).bind(day, key).run()).catch(() => {}));
}

export default {
  async fetch(request, env, ctx) {
    const { pathname, searchParams } = new URL(request.url);
    const latest = LATEST.get(pathname);
    if (latest && (request.method === 'GET' || request.method === 'HEAD')) {
      return new Response(null, { status: 302, headers: { Location: latest, 'Cache-Control': 'no-store' } });
    }
    if (pathname === '/stats.json' && request.method === 'GET') {
      if (searchParams.get('metric') === 'updates') {
        // Publish only closed days so polling cannot reveal when a check happens.
        const { results } = await env.DB.prepare(
          'SELECT day, channel, count FROM update_checks WHERE day < ? ORDER BY day, channel'
        ).bind(utcDay()).all();
        return Response.json({ checks: results }, { headers: { 'Cache-Control': 'public, max-age=300' } });
      }
      const stats = await env.DB.prepare(
        'SELECT COALESCE(SUM(count), 0) AS total, MIN(day) AS since FROM downloads'
      ).first();
      const origin = request.headers.get('Origin');
      return Response.json({ total: stats.total, since: stats.since }, {
        headers: {
          'Cache-Control': 'public, max-age=300',
          'Access-Control-Allow-Origin': SITES.includes(origin) ? origin : SITES[0],
          'Vary': 'Origin',
        },
      });
    }

    const response = await fetch(request);
    if (request.method !== 'GET') return response;
    const range = request.headers.get('Range');
    if (range !== null && !/^bytes=0-\d*$/i.test(range)) return response;

    const channel = CHANNELS.get(pathname);
    // A conditional GET also succeeds when the local database is still current.
    if (channel && (response.ok || response.status === 304)) {
      increment(env, ctx, 'INSERT INTO update_checks(day, channel, count) VALUES (?, ?, 1) '
        + 'ON CONFLICT(day, channel) DO UPDATE SET count = count + 1', channel);
    } else if (response.ok && /^\/eitr-[^/]+\.iso$/.test(pathname)) {
      increment(env, ctx, 'INSERT INTO downloads(day, file, count) VALUES (?, ?, 1) '
        + 'ON CONFLICT(day, file) DO UPDATE SET count = count + 1', pathname.slice(1));
    }
    return response;
  },
};
