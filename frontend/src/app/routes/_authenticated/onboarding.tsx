import { createFileRoute, redirect } from "@tanstack/react-router";
import { queryClient } from "@lib/query-client";
import { onboardingService } from "@services/onboarding";
import { ONBOARDING_QUERY_KEYS } from "@services/onboarding/hooks/query-keys";
import { OnboardingPage } from "@pages/onboarding";

export const Route = createFileRoute("/_authenticated/onboarding")({
  beforeLoad: async () => {
    // Idioma padrão é pt (fallbackLng do i18n); só muda se o usuário escolher
    // explicitamente no language-switcher, cuja escolha fica em localStorage.
    const status = await queryClient.fetchQuery({
      queryKey: ONBOARDING_QUERY_KEYS.status,
      queryFn: onboardingService.getStatus,
      staleTime: 30 * 1000,
    });
    if (status.onboarding_completed) {
      throw redirect({ to: "/dashboard" });
    }
  },
  component: OnboardingPage,
});
