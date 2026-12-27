import { useQuery } from '@tanstack/react-query';
import { organizationService } from '../index';
import { ORGANIZATION_QUERY_KEYS } from '../query-keys';
import type { OrganizationInvite } from '../types';

export function useOrganizationInvites(orgId: string | undefined): {
  invites: OrganizationInvite[];
  isLoading: boolean;
} {
  const { data, isLoading } = useQuery<OrganizationInvite[]>({
    queryKey: ORGANIZATION_QUERY_KEYS.invites(orgId ?? ''),
    queryFn: () => organizationService.listInvites(orgId!),
    staleTime: 60 * 1000,
    enabled: !!orgId,
  });

  return { invites: data ?? [], isLoading };
}
