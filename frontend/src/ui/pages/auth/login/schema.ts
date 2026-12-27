import { z } from 'zod';

export function createLoginSchema(t: (key: string) => string) {
  return z.object({
    email: z
      .string()
      .min(1, t('validation.emailRequired'))
      .email(t('validation.emailInvalid')),
    password: z
      .string()
      .min(1, t('validation.passwordRequired'))
      .min(6, t('validation.passwordMinLength6')),
  });
}

export type LoginFormData = z.infer<ReturnType<typeof createLoginSchema>>;
