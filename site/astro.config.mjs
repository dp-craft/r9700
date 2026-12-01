import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://dp-craft.github.io',
  base: '/r9700',
  trailingSlash: 'always',
  markdown: {
    shikiConfig: {
      theme: 'github-light',
      wrap: false,
    },
  },
});
