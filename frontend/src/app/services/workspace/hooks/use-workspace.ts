import { useQuery } from '@tanstack/react-query';
import { workspaceService } from '@services/workspace';
import { WORKSPACE_QUERY_KEYS } from './query-keys';
import type { WorkspaceDetail } from '../types';

export function useWorkspace(id: string): {
  workspace: WorkspaceDetail | undefined;
  isLoading: boolean;
  error: Error | null;
  refetch: () => void;
} {
  const { data, isLoading, error, refetch } = useQuery<WorkspaceDetail>({
    queryKey: WORKSPACE_QUERY_KEYS.detail(id),
    queryFn: () => workspaceService.get(id),
    staleTime: 5 * 60 * 1000,
    enabled: !!id,
  });

  return {
    workspace: data,
    isLoading,
    error: error as Error | null,
    refetch,
  };
}
