import { useNavigate } from '@tanstack/react-router';
import { useWorkspace } from '@services/workspace/hooks/use-workspace';
import type { WorkspaceDetail } from '@services/workspace/types';

export function useWorkspaceDetailsPageModel(workspaceId: string) {
  const { workspace, isLoading, error, refetch } = useWorkspace(workspaceId);
  const navigate = useNavigate();

  const onEditClick = () => {
    navigate({ to: '/workspaces/$workspaceId/edit', params: { workspaceId } });
  };

  const onGenerateContentClick = () => {
    navigate({ to: '/content/generate' });
  };

  const onBackClick = () => {
    navigate({ to: '/workspaces' });
  };

  return {
    workspace,
    isLoading,
    error,
    refetchWorkspace: refetch,
    onEditClick,
    onBackClick,
    onGenerateContentClick,
  };
}

export type WorkspaceDetailsPageModel = ReturnType<typeof useWorkspaceDetailsPageModel>;
export type { WorkspaceDetail };
