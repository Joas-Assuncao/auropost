import { z } from 'zod';

export const WORD_COUNT_OPTIONS = [600, 1200, 2000] as const;
export const EMAIL_OBJECTIVES = ['promotion', 'newsletter', 'nurture', 'reengagement'] as const;
export const DURATION_OPTIONS = [15, 30, 60] as const;

export function createContentGenerateSchema(t: (key: string) => string) {
  return z
    .object({
      workspace_id: z.string().min(1, t('errors.workspaceRequired')),
      topic: z
        .string()
        .min(1, t('errors.topicRequired'))
        .min(3, t('errors.topicMinLength')),
      content_type: z.enum(['single', 'carousel', 'blog_article', 'email_campaign', 'video_script']),
      slide_count: z.number().min(3).max(7),
      with_text: z.boolean(),
      target_keywords: z.string(),
      word_count: z.union([z.literal(600), z.literal(1200), z.literal(2000)]),
      objective: z.enum(EMAIL_OBJECTIVES),
      include_hero_image: z.boolean(),
      duration_s: z.union([z.literal(15), z.literal(30), z.literal(60)]),
      storyboard: z.boolean(),
      image_model: z.string().optional(),
    })
    .refine(
      (data) => data.content_type !== 'carousel' || (data.slide_count >= 3 && data.slide_count <= 7),
      { message: t('errors.slideCountRange'), path: ['slide_count'] },
    );
}

export type ContentGenerateFormData = z.infer<ReturnType<typeof createContentGenerateSchema>>;
