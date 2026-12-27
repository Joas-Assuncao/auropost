import { useMutation, useQueryClient } from '@tanstack/react-query';

import { contentService } from '@services/content';
import { CONTENT_QUERY_KEYS } from './query-keys';

export function useDeleteContent(workspaceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (contentId: string) => contentService.deleteContent(contentId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: CONTENT_QUERY_KEYS.listByWorkspace(workspaceId) });
    },
  });
}
