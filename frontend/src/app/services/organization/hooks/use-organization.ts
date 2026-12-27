import { useQuery } from '@tanstack/react-query';
import { organizationService } from '../index';
import { ORGANIZATION_QUERY_KEYS } from '../query-keys';
import type { Organization } from '../types';

export function useOrganization(): {
  organization: Organization | undefined;
  isLoading: boolean;
  error: Error | null;
} {
  const { data, isLoading, error } = useQuery<Organization>({
    queryKey: ORGANIZATION_QUERY_KEYS.me(),
    queryFn: organizationService.getMe,
    staleTime: 5 * 60 * 1000,
  });

  return { organization: data, isLoading, error: error as Error | null };
}
