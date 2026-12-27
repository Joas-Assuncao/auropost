import { useQuery } from '@tanstack/react-query';

import { contentService } from '@services/content';
import { CONTENT_QUERY_KEYS } from './query-keys';
import type { ImageModelOption } from '../types';

export function useImageModels(enabled: boolean) {
  const { data, isLoading } = useQuery({
    queryKey: CONTENT_QUERY_KEYS.imageModels,
    queryFn: () => contentService.listImageModels(),
    enabled,
    staleTime: 5 * 60 * 1000,
  });

  const options: ImageModelOption[] = data?.options ?? [];

  return { options, isLoading };
}
