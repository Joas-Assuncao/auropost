import { createFileRoute, redirect } from '@tanstack/react-router';
import { queryClient } from '@lib/query-client';
import { onboardingService } from '@services/onboarding';
import { ONBOARDING_QUERY_KEYS } from '@services/onboarding/hooks/query-keys';
import { tokenStore } from '@services/auth/token-store';

export const Route = createFileRoute('/auth/callback')({
  beforeLoad: async () => {
    const hash = window.location.hash.slice(1);
    const params = new URLSearchParams(hash);
    const idToken = params.get('id_token');

    if (!idToken) {
      throw redirect({ to: '/login' });
    }

    tokenStore.setIdToken(idToken);

    let onboardingCompleted = true;
    try {
      const status = await queryClient.fetchQuery({
        queryKey: ONBOARDING_QUERY_KEYS.status,
        queryFn: onboardingService.getStatus,
        staleTime: 30 * 1000,
      });
      onboardingCompleted = status.onboarding_completed;
    } catch {
      onboardingCompleted = true;
    }

    throw redirect({ to: onboardingCompleted ? '/dashboard' : '/onboarding' });
  },
  component: () => null,
});
