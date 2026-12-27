import { useMutation, useQueryClient } from '@tanstack/react-query';
import { contentService } from '@services/content';
import { CONTENT_QUERY_KEYS } from './query-keys';
import type { RetryImagesResponse } from '../types';

export function useRetryImages(contentId: string) {
  const queryClient = useQueryClient();

  const { mutateAsync, isPending } = useMutation<RetryImagesResponse, Error, void>({
    mutationFn: () => contentService.retryImages(contentId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: CONTENT_QUERY_KEYS.detail(contentId) });
    },
  });

  return { retryImages: mutateAsync, isRetrying: isPending };
}
