import { useMutation, useQueryClient } from '@tanstack/react-query';
import { organizationService } from '../index';
import { ORGANIZATION_QUERY_KEYS } from '../query-keys';

export function useSendInvite(orgId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (email: string) => organizationService.sendInvite(orgId, { email }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ORGANIZATION_QUERY_KEYS.invites(orgId) });
    },
  });
}
