import { useInfiniteQuery } from '@tanstack/react-query';

import { contentService } from '@services/content';
import type { ContentListItem } from '../types';
import { CONTENT_QUERY_KEYS } from './query-keys';

export function useListContents(workspaceId: string | undefined) {
  const query = useInfiniteQuery({
    queryKey: CONTENT_QUERY_KEYS.listByWorkspace(workspaceId!),
    queryFn: ({ pageParam }) =>
      contentService.listByWorkspace(workspaceId!, { cursor: pageParam as string | undefined }),
    getNextPageParam: (lastPage) => lastPage.next_cursor ?? undefined,
    initialPageParam: undefined as string | undefined,
    enabled: !!workspaceId,
  });

  const contents: ContentListItem[] = query.data?.pages.flatMap((p) => p.items) ?? [];

  return {
    contents,
    isLoading: query.isLoading,
    error: query.error,
    fetchNextPage: query.fetchNextPage,
    hasNextPage: query.hasNextPage,
    isFetchingNextPage: query.isFetchingNextPage,
  };
}
