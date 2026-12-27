import { useQuery } from '@tanstack/react-query';

import { contentService } from '@services/content';
import { CONTENT_QUERY_KEYS } from './query-keys';
import { TERMINAL_STATUSES } from '../types';
import type { Content } from '../types';

export function useContent(contentId: string | undefined) {
  const { data, isLoading } = useQuery<Content>({
    queryKey: CONTENT_QUERY_KEYS.detail(contentId!),
    queryFn: () => contentService.getContent(contentId!),
    enabled: !!contentId,
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      if (status && TERMINAL_STATUSES.includes(status)) {
        return false;
      }
      return 25000;
    },
  });

  const hasFailed = data?.status === 'failed';
  const isComplete = !!data?.status && TERMINAL_STATUSES.includes(data.status) && !hasFailed;
  const isPolling = !!contentId && !isComplete && !hasFailed;

  return { content: data, isLoading, isComplete, hasFailed, isPolling };
}
