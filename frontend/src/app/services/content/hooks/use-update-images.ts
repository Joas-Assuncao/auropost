import { useMutation, useQueryClient } from '@tanstack/react-query';
import { contentService } from '@services/content';
import { CONTENT_QUERY_KEYS } from './query-keys';
import type { UpdateImagesRequest, UpdateImagesResponse } from '../types';

export function useUpdateImages(contentId: string) {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending } = useMutation<
    UpdateImagesResponse,
    Error,
    UpdateImagesRequest
  >({
    mutationFn: (params) => contentService.updateImages(contentId, params),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: CONTENT_QUERY_KEYS.detail(contentId) });
    },
  });

  return { updateImages: mutateAsync, isSaving: isPending };
}
