import { z } from 'zod';

import { SCHEDULE_PLATFORMS } from '@services/schedule/types';

export function createScheduleSchema(t: (key: string) => string) {
  return z.object({
    content_id: z.string().uuid(t('create.errors.contentRequired')),
    platform: z.enum(SCHEDULE_PLATFORMS as unknown as [string, ...string[]], {
      errorMap: () => ({ message: t('create.errors.platformRequired') }),
    }),
    scheduled_at: z
      .string()
      .min(1, t('create.errors.dateRequired'))
      .refine((value) => !Number.isNaN(new Date(value).getTime()), {
        message: t('create.errors.dateInvalid'),
      }),
  });
}

export type CreateScheduleFormData = z.infer<ReturnType<typeof createScheduleSchema>>;
