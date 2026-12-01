import { getCollection, type CollectionEntry } from 'astro:content';

export type BlogPost = CollectionEntry<'posts'>;
export type PostLang = 'ko' | 'en';

export function getCleanSlug(post: BlogPost): string {
  return post.data.lang === 'en' ? post.id.replace(/^en-/, '') : post.id;
}

export function getPostPath(post: BlogPost): string {
  const slug = getCleanSlug(post);
  return post.data.lang === 'en' ? `/en/posts/${slug}/` : `/posts/${slug}/`;
}

export function getTranslationPath(post: BlogPost): string | undefined {
  const target = post.data.translationSlug?.trim();
  if (!target) return undefined;
  const clean = target.replace(/^en-/, '');
  return post.data.lang === 'en' ? `/posts/${clean}/` : `/en/posts/${clean}/`;
}

/**
 * 예약 발행 + 언어별 필터:
 * - draft === true 인 글 제외
 * - pubDate가 현재 빌드 시각(now)보다 미래인 글 제외
 * - lang 지정 시 해당 언어 글만 반환 (기본 'ko')
 */
export async function getPublishedPosts(
  lang: PostLang = 'ko',
  now: Date = new Date()
): Promise<BlogPost[]> {
  const includeFuture = import.meta.env.INCLUDE_FUTURE_POSTS === 'true';
  const posts = await getCollection('posts', ({ data }) => {
    if (data.draft) return false;
    if ((data.lang ?? 'ko') !== lang) return false;
    if (includeFuture) return true;
    return data.pubDate.getTime() <= now.getTime();
  });

  return posts.sort((a, b) => b.data.pubDate.getTime() - a.data.pubDate.getTime());
}

export function getRelatedPosts(current: BlogPost, allPosts: BlogPost[], limit = 3): BlogPost[] {
  const currentTags = new Set(current.data.tags);
  return allPosts
    .filter((post) => post.id !== current.id)
    .map((post) => {
      let score = 0;
      if (post.data.category === current.data.category) score += 2;
      for (const tag of post.data.tags) {
        if (currentTags.has(tag)) score += 1;
      }
      return { post, score };
    })
    .sort((a, b) => b.score - a.score || b.post.data.pubDate.getTime() - a.post.data.pubDate.getTime())
    .slice(0, limit)
    .map((item) => item.post);
}

export function estimateReadingMinutes(
  body: string | undefined,
  explicit?: number,
  lang: PostLang = 'ko'
): number {
  if (explicit && explicit > 0) return explicit;
  if (!body) return 3;
  const plain = body.replace(/[#*`>\-\[\]()!_]/g, ' ').trim();
  if (lang === 'en') {
    const words = plain.split(/\s+/).filter(Boolean).length;
    return Math.max(2, Math.round(words / 220));
  }
  const charCount = plain.replace(/\s+/g, '').length;
  return Math.max(2, Math.round(charCount / 550));
}
