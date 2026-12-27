import { useQuery } from '@tanstack/react-query';
import { integrationsService } from '@services/integrations';
import type { ConnectedAccount } from '@services/integrations/types';
import { INTEGRATIONS_QUERY_KEYS } from './query-keys';

export function useConnectedAccounts(workspaceId: string): {
  accounts: ConnectedAccount[];
  isLoading: boolean;
  error: unknown;
} {
  const { data, isLoading, error } = useQuery<ConnectedAccount[]>({
    queryKey: INTEGRATIONS_QUERY_KEYS.all(workspaceId),
    queryFn: () => integrationsService.list(workspaceId),
    enabled: Boolean(workspaceId),
    staleTime: 60 * 1000,
  });

  return {
    accounts: data ?? [],
    isLoading,
    error,
  };
}
