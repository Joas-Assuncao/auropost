import { z } from 'zod';

export function createIdeaFormSchema(t: (key: string) => string) {
  return z.object({
    title: z
      .string()
      .min(1, t('errors.titleRequired'))
      .max(255, t('errors.titleMaxLength')),
    description: z.string().min(1, t('errors.descriptionRequired')),
    priority: z.enum(['low', 'medium', 'high', 'urgent'], {
      errorMap: () => ({ message: t('errors.priorityRequired') }),
    }),
    channelSuggestions: z
      .array(z.enum(['instagram', 'facebook', 'linkedin', 'twitter', 'tiktok']))
      .optional()
      .default([]),
    referenceUrl: z
      .string()
      .url(t('errors.invalidUrl'))
      .optional()
      .or(z.literal(''))
      .transform((val) => (val === '' ? null : val ?? null))
      .nullable(),
  });
}

export type IdeaFormData = z.infer<ReturnType<typeof createIdeaFormSchema>>;
