import rss from '@astrojs/rss';
import { getCollection } from 'astro:content';
import type { APIContext } from 'astro';

export async function GET(context: APIContext) {
  const articles = await getCollection('articles');
  return rss({
    title: 'R9700 Local LLM Benchmarks',
    description: 'Measurement-backed local LLM inference benchmarks on AMD Radeon AI PRO R9700 (RDNA4, 32 GB).',
    site: context.site ?? 'https://dp-craft.github.io/r9700/',
    items: articles.map((entry) => ({
      title: entry.data.title,
      description: entry.data.description,
      pubDate: new Date(entry.data.published !== 'none' ? entry.data.published : entry.data.updated),
      link: `/r9700/articles/${entry.id}/`,
    })),
  });
}
