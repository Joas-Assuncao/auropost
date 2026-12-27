import { useMutation, useQueryClient } from '@tanstack/react-query';

import { contentService } from '@services/content';
import type { UpdateContentRequest } from '../types';
import { CONTENT_QUERY_KEYS } from './query-keys';

interface UpdateContentVariables {
  contentId: string;
  payload: UpdateContentRequest;
}

export function useUpdateContent(workspaceId: string) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ contentId, payload }: UpdateContentVariables) =>
      contentService.updateContent(contentId, payload),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: CONTENT_QUERY_KEYS.detail(data.id) });
      queryClient.invalidateQueries({ queryKey: CONTENT_QUERY_KEYS.listByWorkspace(workspaceId) });
    },
  });
}
