import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { getPostPath, getPublishedPosts } from '../../lib/posts';
import { EN_SITE_DESCRIPTION, EN_SITE_TITLE } from '../../lib/site';
import { withBase } from '../../lib/url';

export async function GET(context: APIContext) {
  const posts = await getPublishedPosts('en');
  return rss({
    title: `${EN_SITE_TITLE} (English Edition)`,
    description: EN_SITE_DESCRIPTION,
    site: context.site ?? 'https://example.github.io',
    items: posts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.pubDate,
      description: post.data.description,
      link: withBase(getPostPath(post)),
      categories: [post.data.category, ...post.data.tags],
    })),
  });
}
