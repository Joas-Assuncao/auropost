import { z } from 'zod';

export const INDUSTRY_OPTIONS = [
  'fashion',
  'technology',
  'food',
  'health',
  'education',
  'services',
  'retail',
  'finance',
  'entertainment',
  'automotive',
  'luxury',
  'travel',
  'real_estate',
  'construction',
  'other',
] as const;

export type IndustryOption = (typeof INDUSTRY_OPTIONS)[number];

export function updateWorkspaceSchema(t: (key: string) => string) {
  return z.object({
    name: z.string().min(1, t('edit.errors.nameRequired')).max(120),
    industry: z.enum(INDUSTRY_OPTIONS, {
      errorMap: () => ({ message: t('edit.errors.industryRequired') }),
    }),
    business_description: z.string().optional(),
    products_services: z.string().optional(),
    competitors: z.string().optional(),
    positioning: z.string().optional(),
    visual_style: z.string().optional(),
    visual_identity: z.string().optional(),
    voice_tones: z.array(z.string()).optional(),
    approved_vocabulary: z.array(z.string()).optional(),
    forbidden_terms: z.array(z.string()).optional(),
  });
}

export type WorkspaceEditFormData = z.infer<ReturnType<typeof updateWorkspaceSchema>>;
