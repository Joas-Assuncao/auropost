import { useQuery } from '@tanstack/react-query';
import { workspaceService } from '@services/workspace';
import { WORKSPACE_QUERY_KEYS } from './query-keys';
import type { Workspace } from '../types';

export function useWorkspaces(): {
  workspaces: Workspace[];
  isLoading: boolean;
} {
  const { data, isLoading } = useQuery<Workspace[]>({
    queryKey: WORKSPACE_QUERY_KEYS.all,
    queryFn: workspaceService.list,
    staleTime: 5 * 60 * 1000,
  });

  return {
    workspaces: data ?? [],
    isLoading,
  };
}
