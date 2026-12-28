import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const affiliateItemSchema = z.object({
  title: z.string(),
  subtitle: z.string().optional(),
  url: z.string().url(),
  badge: z.string().optional(),
  buttonText: z.string().optional(),
});

const posts = defineCollection({
  loader: glob({ pattern: '**/*.{md,mdx}', base: './src/content/posts' }),
  schema: z.object({
    lang: z.enum(['ko', 'en']).default('ko'),
    translationSlug: z.string().optional(),
    title: z.string(),
    description: z.string(),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    category: z.string().default('이슈·트렌드'),
    tags: z.array(z.string()).default([]),
    heroImage: z.string().optional(),
    heroAlt: z.string().optional(),
    readingMinutes: z.number().int().positive().optional(),
    sourceNote: z.string().optional(),
    affiliateItems: z.array(affiliateItemSchema).default([]),
    affiliateDisclosure: z.string().optional(),
    recommendedTool: z.string().optional(),
    xShare: z.boolean().default(false),
    noindex: z.boolean().default(false),
    draft: z.boolean().default(false),
  }),
});

export const collections = { posts };
