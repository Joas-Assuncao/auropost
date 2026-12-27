import { useMutation } from '@tanstack/react-query';
import { billingService } from '@services/billing';

export function useCreatePortalSession() {
  const { mutateAsync, isPending, error } = useMutation({
    mutationFn: (returnUrl: string) => billingService.createPortalSession(returnUrl),
  });

  return { createPortalSession: mutateAsync, isPending, error };
}
