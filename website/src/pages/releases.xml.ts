import type { APIContext } from 'astro';
import roadmap from '../data/roadmap.json';
import releaseDates from '../data/release-dates.json';
import download from '../data/download.json';

// An RSS feed of published releases, so trackers such as DistroWatch notice a new
// version without checking the site by hand. release-dates.json lists each release
// whose ISO was published; the roadmap supplies its codename, stage and summary.
const escapeXml = (text: string) => text.replace(/[<>&'"]/g, character => `&${{'<': 'lt', '>': 'gt', '&': 'amp', "'": 'apos', '"': 'quot'}[character]};`);
const rfc822 = (date: string) => new Date(`${date}T00:00:00Z`).toUTCString();

export function GET({ site }: APIContext) {
  if (!site) throw new Error('A public site URL is required for the releases feed.');
  const dates: Record<string, string> = releaseDates;
  if (!dates[download.version]) throw new Error(`Add ${download.version} to src/data/release-dates.json.`);
  const published = Object.entries(dates)
    .sort(([, first], [, second]) => second.localeCompare(first))
    .map(([version, date]) => {
      const row = roadmap.find(release => release.version === version);
      if (!row) throw new Error(`${version} is not in the release table in distro/RELEASES.md.`);
      return {...row, date};
    });
  const items = published.map(release => {
    const current = release.version === download.version;
    const link = current ? new URL('/whats-new/', site).href : `https://github.com/eitr-org/eitr/releases/tag/v${release.version}`;
    const summary = current ? `${release.milestone}. Download: ${download.url} (SHA-256 ${download.sha256})` : `${release.milestone}.`;
    return `    <item>
      <title>${escapeXml(`Eitr Linux ${release.version} ${release.codename} (${release.stage})`)}</title>
      <link>${escapeXml(link)}</link>
      <guid isPermaLink="false">eitr-${escapeXml(release.version)}</guid>
      <pubDate>${rfc822(release.date)}</pubDate>
      <description>${escapeXml(summary)}</description>
    </item>`;
  }).join('\n');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Eitr Linux releases</title>
    <link>${new URL('/', site).href}</link>
    <atom:link href="${new URL('/releases.xml', site).href}" rel="self" type="application/rss+xml" />
    <description>New Eitr Linux releases and their ISO downloads.</description>
    <language>en</language>
    <lastBuildDate>${rfc822(published[0].date)}</lastBuildDate>
${items}
  </channel>
</rss>
`, { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } });
}
