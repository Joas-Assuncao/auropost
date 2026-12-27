import { useNavigate } from '@tanstack/react-router';
import { useListContents } from '@services/content/hooks/use-list-contents';
import type { ContentListItem } from '@services/content/types';

export function useWorkspaceContentsPageModel(workspaceId: string) {
  const { contents, isLoading, error, fetchNextPage, hasNextPage, isFetchingNextPage } = useListContents(workspaceId);
  const navigate = useNavigate();

  const onContentClick = (contentId: string) => {
    navigate({
      to: '/workspaces/$workspaceId/contents/$contentId',
      params: { workspaceId, contentId },
    });
  };

  const onGenerateClick = () => {
    navigate({ to: '/content/generate' });
  };

  const onBackClick = () => {
    navigate({ to: '/workspaces/$workspaceId', params: { workspaceId } });
  };

  return {
    contents,
    isLoading,
    error,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
    onContentClick,
    onGenerateClick,
    onBackClick,
  };
}

export type WorkspaceContentsPageModel = ReturnType<typeof useWorkspaceContentsPageModel>;
export type { ContentListItem };
