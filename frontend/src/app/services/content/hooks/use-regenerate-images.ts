import { useMutation, useQueryClient } from '@tanstack/react-query';
import { contentService } from '@services/content';
import { CONTENT_QUERY_KEYS } from './query-keys';
import type { RegenerateImagesRequest, RegenerateImagesResponse } from '../types';

export function useRegenerateImages(contentId: string) {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending } = useMutation<
    RegenerateImagesResponse,
    Error,
    RegenerateImagesRequest
  >({
    mutationFn: (params) => contentService.regenerateImages(contentId, params),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: CONTENT_QUERY_KEYS.detail(contentId) });
    },
  });

  return { regenerateImages: mutateAsync, isRegenerating: isPending };
}
