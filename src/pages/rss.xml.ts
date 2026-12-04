import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import profile from '../data/profile.json';

function escapeXml(str: string): string {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');
}

export const GET: APIRoute = async () => {
  const site = 'https://portfolio.kousikkumersen.workers.dev';

  const [projects, reviews, books] = await Promise.all([
    getCollection('projects'),
    getCollection('reviews'),
    getCollection('books'),
  ]);

  const items = [
    ...projects.map((p) => ({
      title: `[Project] ${p.data.title}`,
      description: p.data.description,
      link: `${site}/projects/${p.id}`,
      date: p.data.date,
    })),
    ...reviews.map((r) => ({
      title: `[${r.data.type}] ${r.data.title} (${r.data.year}) — ${r.data.rating}/10`,
      description: r.data.verdict,
      link: `${site}/reviews/${r.id}`,
      date: r.data.date,
    })),
    ...books.map((b) => ({
      title: `[Book] ${b.data.title} by ${b.data.author} — ${b.data.rating}/10`,
      description: b.data.verdict,
      link: `${site}/books/${b.id}`,
      date: b.data.date,
    })),
  ].sort((a, b) => b.date.valueOf() - a.date.valueOf());

  const itemsXml = items
    .map(
      (item) => `    <item>
      <title>${escapeXml(item.title)}</title>
      <link>${item.link}</link>
      <guid isPermaLink="true">${item.link}</guid>
      <pubDate>${item.date.toUTCString()}</pubDate>
      <description>${escapeXml(item.description)}</description>
    </item>`
    )
    .join('\n');

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>${escapeXml(profile.name)}</title>
    <link>${site}</link>
    <description>${escapeXml(profile.tagline)}</description>
    <language>en-us</language>
    <atom:link href="${site}/rss.xml" rel="self" type="application/rss+xml" />
${itemsXml}
  </channel>
</rss>`;

  return new Response(xml, {
    headers: {
      'Content-Type': 'application/xml; charset=utf-8',
    },
  });
};
