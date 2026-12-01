import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const articles = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/articles' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    articleId: z.string(),
    folder: z.string(),
    updated: z.string(),
    published: z.string(),
    version: z.string(),
    ogImage: z.string().optional(),
  }),
});

export const collections = { articles };
