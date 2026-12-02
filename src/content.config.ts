import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

/* Blog posts: one Markdown file each in src/content/blog/. Set draft: true to keep a post off the site. */
const blog = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/blog' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    date: z.coerce.date(),
    tags: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
  }),
});

export const collections = { blog };
