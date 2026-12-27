import { useMutation, useQueryClient } from '@tanstack/react-query';
import { integrationsService } from '@services/integrations';
import type { SocialPlatform } from '@services/integrations/types';
import { INTEGRATIONS_QUERY_KEYS } from './query-keys';

export function useDisconnectAccount(workspaceId: string) {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending, error } = useMutation({
    mutationFn: (platform: SocialPlatform) => integrationsService.disconnect(workspaceId, platform),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: INTEGRATIONS_QUERY_KEYS.all(workspaceId) });
    },
  });

  return {
    disconnect: mutateAsync,
    isPending,
    error,
  };
}
