import { getCollection, type CollectionEntry } from 'astro:content';

export type BlogPost = CollectionEntry<'posts'>;

/**
 * 예약 발행 핵심 로직:
 * - draft === true 인 글 제외
 * - pubDate가 현재 빌드 시각(now)보다 미래인 글 제외
 *
 * GitHub Actions가 매일 정해진 시각에 사이트를 재빌드하면,
 * 예약 시각이 도래한 글들이 자동으로 사이트, RSS, 사이트맵에 공개됩니다.
 */
export async function getPublishedPosts(now: Date = new Date()): Promise<BlogPost[]> {
  const includeFuture = import.meta.env.INCLUDE_FUTURE_POSTS === 'true';
  const posts = await getCollection('posts', ({ data }) => {
    if (data.draft) return false;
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

export function estimateReadingMinutes(body: string | undefined, explicit?: number): number {
  if (explicit && explicit > 0) return explicit;
  if (!body) return 3;
  const plain = body.replace(/[#*`>\-\[\]()!_]/g, ' ').trim();
  const charCount = plain.replace(/\s+/g, '').length;
  return Math.max(2, Math.round(charCount / 550));
}
