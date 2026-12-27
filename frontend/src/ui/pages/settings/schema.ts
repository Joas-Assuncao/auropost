import { z } from 'zod';

export function inviteFormSchema(t: (key: string) => string) {
  return z.object({
    email: z.string().email(t('inviteForm.errors.invalidEmail')),
  });
}

export type InviteFormData = z.infer<ReturnType<typeof inviteFormSchema>>;
