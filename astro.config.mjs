import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

const site = process.env.SITE_URL || 'https://hub-bin.github.io';
const rawBase = process.env.BASE_PATH || '/';
const base = rawBase.startsWith('/') ? rawBase : `/${rawBase}`;

function rehypeBaseImages(basePath) {
  const cleanBase = basePath.endsWith('/') ? basePath.slice(0, -1) : basePath;
  return () => (tree) => {
    if (!cleanBase) return;
    const visit = (node) => {
      if (node && node.type === 'element' && node.tagName === 'img' && node.properties) {
        const src = node.properties.src;
        if (typeof src === 'string' && src.startsWith('/images/')) {
          node.properties.src = `${cleanBase}${src}`;
        }
      }
      if (Array.isArray(node?.children)) {
        for (const child of node.children) visit(child);
      }
    };
    visit(tree);
  };
}

export default defineConfig({
  site,
  base,
  trailingSlash: 'always',
  integrations: [
    sitemap({
      filter: (page) => !page.includes('/tags/'),
      i18n: {
        defaultLocale: 'ko',
        locales: {
          ko: 'ko-KR',
          en: 'en-US',
        },
      },
    }),
  ],
  markdown: {
    rehypePlugins: [rehypeBaseImages(base)],
    shikiConfig: {
      theme: 'github-light',
    },
  },
});
