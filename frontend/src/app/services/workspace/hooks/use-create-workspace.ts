import { useMutation, useQueryClient } from '@tanstack/react-query';
import { workspaceService } from '@services/workspace';
import { WORKSPACE_QUERY_KEYS } from './query-keys';
import type { CreateWorkspaceInput } from '../types';

export function useCreateWorkspace() {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending, error } = useMutation({
    mutationFn: (input: CreateWorkspaceInput) => workspaceService.create(input),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: WORKSPACE_QUERY_KEYS.all });
    },
  });

  return {
    create: mutateAsync,
    isPending,
    error,
  };
}
