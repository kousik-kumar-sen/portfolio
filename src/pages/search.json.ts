import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';

export const GET: APIRoute = async () => {
  const [projects, reviews, books] = await Promise.all([
    getCollection('projects'),
    getCollection('reviews'),
    getCollection('books'),
  ]);

  const items = [
    ...projects.map((p) => ({
      title: p.data.title,
      category: 'Project',
      url: `/projects/${p.id}`,
      subtitle: p.data.description,
      meta: p.data.status,
      date: p.data.date.valueOf(),
      keywords: [p.data.title, p.data.status, p.data.description, ...p.data.tags].join(' ').toLowerCase(),
    })),
    ...reviews.map((r) => ({
      title: `${r.data.title} (${r.data.year})`,
      category: 'Review',
      url: `/reviews/${r.id}`,
      subtitle: r.data.verdict,
      meta: `${r.data.type} • ${r.data.rating}/10`,
      date: r.data.date.valueOf(),
      keywords: [r.data.title, String(r.data.year), r.data.type, r.data.verdict, ...r.data.genre].join(' ').toLowerCase(),
    })),
    ...books.map((b) => ({
      title: b.data.title,
      category: 'Book',
      url: `/books/${b.id}`,
      subtitle: b.data.verdict,
      meta: `by ${b.data.author} • ${b.data.rating}/10`,
      date: b.data.date.valueOf(),
      keywords: [b.data.title, b.data.author, b.data.verdict].join(' ').toLowerCase(),
    })),
  ].sort((a, b) => b.date - a.date);

  return new Response(JSON.stringify(items), {
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
    },
  });
};
