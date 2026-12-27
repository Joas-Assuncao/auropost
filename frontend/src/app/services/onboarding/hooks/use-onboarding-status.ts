import { useQuery } from "@tanstack/react-query";
import { onboardingService } from "@services/onboarding";
import { ONBOARDING_QUERY_KEYS } from "./query-keys";

export function useOnboardingStatus() {
  const { data, isLoading, error } = useQuery({
    queryKey: ONBOARDING_QUERY_KEYS.status,
    queryFn: onboardingService.getStatus,
    staleTime: 30 * 1000,
  });

  return {
    status: data,
    isLoading,
    error,
  };
}
