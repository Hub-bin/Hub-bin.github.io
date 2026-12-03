import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { getCleanSlug, getPostPath, getPublishedPosts } from '../../lib/posts';
import { EN_SITE_DESCRIPTION, EN_SITE_TITLE } from '../../lib/site';
import { withBase } from '../../lib/url';

/**
 * 영문 X(Twitter) 전용 선별 RSS 피드 (/en/rss-x.xml)
 * - 영문 글 자체에 `xShare: true`가 있거나, 연결된 한국어 원글에 `xShare: true`가 설정된 핵심 글만 자동 선별합니다.
 * - Buffer Free의 여유 채널에 영문 전용 X 계정을 연결할 때 바로 연동할 수 있습니다.
 */
export async function GET(context: APIContext) {
  const [koPosts, enPosts] = await Promise.all([
    getPublishedPosts('ko'),
    getPublishedPosts('en'),
  ]);

  const curatedSlugs = new Set(
    koPosts
      .filter((post) => post.data.xShare === true)
      .map((post) => post.data.translationSlug || getCleanSlug(post))
  );

  const selectedEnPosts = enPosts.filter(
    (post) =>
      post.data.xShare === true ||
      curatedSlugs.has(post.data.translationSlug || getCleanSlug(post))
  );

  return rss({
    title: `${EN_SITE_TITLE} · Curated X Feed`,
    description: EN_SITE_DESCRIPTION,
    site: context.site ?? 'https://hub-bin.github.io',
    items: selectedEnPosts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.pubDate,
      description: post.data.description,
      link: withBase(getPostPath(post)),
      categories: [post.data.category, ...post.data.tags],
    })),
  });
}
