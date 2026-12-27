import { useInfiniteQuery, useQuery } from '@tanstack/react-query';

import { ideaService } from '@services/idea';
import type { IIdea, IGetIdeasParams } from '@app/entities/idea.entity';
import { IDEA_QUERY_KEYS } from './query-keys';

export function useIdeas(params: IGetIdeasParams) {
  const query = useInfiniteQuery({
    queryKey: IDEA_QUERY_KEYS.list(params),
    queryFn: ({ pageParam }) =>
      ideaService.listIdeas({ ...params, cursor: pageParam as string | undefined }),
    getNextPageParam: (lastPage) => lastPage.next_cursor ?? undefined,
    initialPageParam: undefined as string | undefined,
    enabled: !!params.workspaceId,
  });

  const ideas = query.data?.pages.flatMap((p) => p.ideas) ?? [];
  const total = query.data?.pages[0]?.total ?? 0;

  return {
    ideas,
    total,
    isLoading: query.isLoading,
    error: query.error,
    fetchNextPage: query.fetchNextPage,
    hasNextPage: query.hasNextPage,
    isFetchingNextPage: query.isFetchingNextPage,
  };
}

export function useIdea(id: string) {
  const { data, isLoading, error } = useQuery<IIdea>({
    queryKey: IDEA_QUERY_KEYS.detail(id),
    queryFn: () => ideaService.getIdeaById(id),
    enabled: !!id,
  });

  return { idea: data, isLoading, error };
}
