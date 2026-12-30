import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { readdirSync, readFileSync } from 'node:fs';

/* The blog enters the sitemap only once it has three live posts, the same rule as the header link. */
const livePosts = (() => {
  try {
    return readdirSync('./src/content/blog').filter((f) => f.endsWith('.md'))
      .filter((f) => !/^draft:\s*true/m.test(readFileSync(`./src/content/blog/${f}`, 'utf8'))).length;
  } catch { return 0; }
})();

export default defineConfig({
  site: 'https://yousufagha.github.io',
  build: { inlineStylesheets: 'always' },
  integrations: [sitemap({ customPages: ['https://yousufagha.github.io/pile-showcase/', 'https://yousufagha.github.io/pile-showcase/in/'], filter: (page) => !page.includes('/404') && (livePosts >= 3 || !page.includes('/blog')) })],
});
