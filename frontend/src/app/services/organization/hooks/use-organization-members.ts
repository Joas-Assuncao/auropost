import { useQuery } from '@tanstack/react-query';
import { organizationService } from '../index';
import { ORGANIZATION_QUERY_KEYS } from '../query-keys';
import type { OrganizationMember } from '../types';

export function useOrganizationMembers(orgId: string | undefined): {
  members: OrganizationMember[];
  isLoading: boolean;
} {
  const { data, isLoading } = useQuery<OrganizationMember[]>({
    queryKey: ORGANIZATION_QUERY_KEYS.members(orgId ?? ''),
    queryFn: () => organizationService.listMembers(orgId!),
    staleTime: 2 * 60 * 1000,
    enabled: !!orgId,
  });

  return { members: data ?? [], isLoading };
}
