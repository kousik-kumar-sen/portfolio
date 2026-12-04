import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const projects = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/projects' }),
  schema: z.object({
    cover: z.string().optional(),
    title: z.string(),
    description: z.string(),
    date: z.coerce.date(),
    status: z.enum(['In Progress', 'Completed', 'Idea']).default('In Progress'),
    tags: z.array(z.string()).default([]),
    repo: z.string().url().optional(),
  }),
});

const reviews = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/reviews' }),
  schema: z.object({
    cover: z.string().optional(),
    title: z.string(),
    type: z.enum(['Movie', 'Web Series']),
    year: z.number(),
    rating: z.number().min(1).max(10),
    genre: z.array(z.string()).default([]),
    date: z.coerce.date(),
    verdict: z.string(),
  }),
});

const books = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/books' }),
  schema: z.object({
    cover: z.string().optional(),
    title: z.string(),
    author: z.string(),
    rating: z.number().min(1).max(10),
    date: z.coerce.date(),
    verdict: z.string(),
  }),
});

export const collections = { projects, reviews, books };

