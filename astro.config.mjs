import fs from 'node:fs';
import path from 'node:path';
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

const site = process.env.SITE_URL || 'https://hub-bin.github.io';
const rawBase = process.env.BASE_PATH || '/';
const base = rawBase.startsWith('/') ? rawBase : `/${rawBase}`;
const cleanBase = base.endsWith('/') ? base.slice(0, -1) : base;

function toUrlSlug(value) {
  return (
    value
      .trim()
      .toLowerCase()
      .replace(/\s+/g, '-')
      .replace(/[^\p{L}\p{N}-]+/gu, '')
      .replace(/-+/g, '-')
      .replace(/^-|-$/g, '') || 'etc'
  );
}

function unquoteYamlScalar(raw) {
  const trimmed = raw.trim();
  if (
    (trimmed.startsWith("'") && trimmed.endsWith("'")) ||
    (trimmed.startsWith('"') && trimmed.endsWith('"'))
  ) {
    return trimmed.slice(1, -1).trim();
  }
  return trimmed;
}

function readFrontmatterField(frontmatter, key) {
  const match = frontmatter.match(new RegExp(`^${key}:\\s*(.+)$`, 'm'));
  return match ? unquoteYamlScalar(match[1]) : '';
}

function buildSitemapLastmodMap() {
  const map = new Map();
  const postsDir = path.resolve(process.cwd(), 'src/content/posts');
  if (!fs.existsSync(postsDir)) return map;

  const nowMs = Date.now();
  const includeFuture = process.env.INCLUDE_FUTURE_POSTS === 'true';

  const setLatest = (routePath, isoDate) => {
    const prev = map.get(routePath);
    if (!prev || isoDate > prev) {
      map.set(routePath, isoDate);
    }
  };

  for (const filename of fs.readdirSync(postsDir)) {
    if (!filename.endsWith('.md')) continue;
    const raw = fs.readFileSync(path.join(postsDir, filename), 'utf8');
    const fmMatch = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/);
    if (!fmMatch) continue;
    const fm = fmMatch[1];

    if (readFrontmatterField(fm, 'draft') === 'true') continue;

    const pubRaw = readFrontmatterField(fm, 'pubDate');
    const pubDate = pubRaw ? new Date(pubRaw) : null;
    if (!pubDate || Number.isNaN(pubDate.getTime())) continue;
    if (!includeFuture && pubDate.getTime() > nowMs) continue;

    const updatedRaw = readFrontmatterField(fm, 'updatedDate');
    const updatedDate = updatedRaw ? new Date(updatedRaw) : null;
    const effectiveDate =
      updatedDate && !Number.isNaN(updatedDate.getTime()) && updatedDate > pubDate
        ? updatedDate
        : pubDate;
    const iso = effectiveDate.toISOString();

    const lang = readFrontmatterField(fm, 'lang') || 'ko';
    const category = readFrontmatterField(fm, 'category');
    const id = filename.slice(0, -3);

    if (lang === 'en') {
      const cleanSlug = id.replace(/^en-/, '');
      setLatest(`/en/posts/${cleanSlug}/`, iso);
      setLatest('/en/', iso);
      setLatest('/en/archive/', iso);
      if (category) {
        setLatest(`/en/category/${toUrlSlug(category)}/`, iso);
      }
    } else {
      setLatest(`/posts/${id}/`, iso);
      setLatest('/', iso);
      setLatest('/archive/', iso);
      if (category) {
        setLatest(`/category/${toUrlSlug(category)}/`, iso);
      }
    }
  }

  return map;
}

const sitemapLastmodMap = buildSitemapLastmodMap();

function rehypeBaseImages(basePath) {
  const normalizedBase = basePath.endsWith('/') ? basePath.slice(0, -1) : basePath;
  return () => (tree) => {
    if (!normalizedBase) return;
    const visit = (node) => {
      if (node && node.type === 'element' && node.tagName === 'img' && node.properties) {
        const src = node.properties.src;
        if (typeof src === 'string' && src.startsWith('/images/')) {
          node.properties.src = `${normalizedBase}${src}`;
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
      serialize(item) {
        try {
          const decodedPath = decodeURIComponent(new URL(item.url).pathname);
          const relPath =
            cleanBase && decodedPath.startsWith(cleanBase)
              ? decodedPath.slice(cleanBase.length) || '/'
              : decodedPath;
          const lastmod = sitemapLastmodMap.get(relPath);
          if (lastmod) {
            item.lastmod = lastmod;
          }
        } catch {
          // Keep default item unchanged if URL parsing fails
        }
        return item;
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
