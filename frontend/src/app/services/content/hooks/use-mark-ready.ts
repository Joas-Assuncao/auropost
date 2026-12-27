import { useMutation, useQueryClient } from '@tanstack/react-query';

import { contentService } from '@services/content';
import { CONTENT_QUERY_KEYS } from './query-keys';

export function useMarkReady(workspaceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (contentId: string) => contentService.markReady(contentId),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: CONTENT_QUERY_KEYS.listByWorkspace(workspaceId) });
      queryClient.invalidateQueries({ queryKey: CONTENT_QUERY_KEYS.detail(data.id) });
    },
  });
}
