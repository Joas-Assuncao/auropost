import { z } from 'zod';

import { SCHEDULE_PLATFORMS } from '@services/schedule/types';

export function editScheduleSchema(t: (key: string) => string) {
  return z.object({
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

export type EditScheduleFormData = z.infer<ReturnType<typeof editScheduleSchema>>;
