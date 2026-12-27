import { useMutation, useQueryClient } from '@tanstack/react-query';
import { workspaceService } from '@services/workspace';
import { WORKSPACE_QUERY_KEYS } from './query-keys';
import type { UpdateWorkspaceInput } from '../types';

export function useUpdateWorkspace(id: string) {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending, error } = useMutation({
    mutationFn: (input: UpdateWorkspaceInput) => workspaceService.update(id, input),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: WORKSPACE_QUERY_KEYS.all });
      queryClient.invalidateQueries({ queryKey: WORKSPACE_QUERY_KEYS.detail(id) });
    },
  });

  return {
    update: mutateAsync,
    isPending,
    error,
  };
}
