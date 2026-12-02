import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { getPublishedPosts } from '../lib/posts';
import { SITE_DESCRIPTION, SITE_TITLE } from '../lib/site';
import { withBase } from '../lib/url';

/**
 * X(Twitter) 자동 발행용 선별 RSS 피드 (/rss-x.xml)
 * - 프론트매터에 `xShare: true`가 설정된 한국어 공개 글만 노출합니다.
 * - 하루 발행 글이 많아도 핵심 1~3편만 선별해 IFTTT → Buffer → X로 전송할 수 있습니다.
 */
export async function GET(context: APIContext) {
  const posts = (await getPublishedPosts('ko')).filter((post) => post.data.xShare === true);
  return rss({
    title: `${SITE_TITLE} · X 선별 피드`,
    description: SITE_DESCRIPTION,
    site: context.site ?? 'https://hub-bin.github.io',
    items: posts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.pubDate,
      description: post.data.description,
      link: withBase(`/posts/${post.id}/`),
      categories: [post.data.category, ...post.data.tags],
    })),
  });
}
