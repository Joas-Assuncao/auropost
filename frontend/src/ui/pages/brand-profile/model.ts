import { useOnboardingStatus } from '@services/onboarding/hooks/use-onboarding-status';
import { useStep2Query } from '@services/onboarding/step-2';
import { useStep5ContentQuery } from '@services/onboarding/step-5';

export function useBrandProfileModel() {
  const { status, isLoading: statusLoading } = useOnboardingStatus();
  const { data: dna, isLoading: dnaLoading } = useStep2Query();
  const { data: pieces = [], isLoading: piecesLoading } = useStep5ContentQuery();

  return {
    isLoading: statusLoading || dnaLoading || piecesLoading,
    brand: status
      ? {
          name: status.workspace_name,
          logoUrl: status.logo_url,
          siteUrl: status.site_url,
          instagramUrl: status.instagram_url,
        }
      : null,
    dna: dna ?? null,
    pieces,
  };
}
