import { useNavigate } from '@tanstack/react-router';
import { useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { useState } from 'react';
import { useWorkspaces } from '@services/workspace/hooks/use-workspaces';
import { useCreateWorkspace } from '@services/workspace/hooks/use-create-workspace';
import { ONBOARDING_QUERY_KEYS } from '@services/onboarding/hooks/query-keys';

export function useWorkspacesPageModel() {
  const { t } = useTranslation('workspaces');
  const { workspaces, isLoading } = useWorkspaces();
  const { create, isPending } = useCreateWorkspace();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [error, setError] = useState<string | null>(null);

  const startNewWorkspaceOnboarding = async () => {
    setError(null);
    try {
      await create({ name: t('defaultName'), industry: 'unknown' });
      await queryClient.invalidateQueries({ queryKey: ONBOARDING_QUERY_KEYS.status });
      navigate({ to: '/onboarding' });
    } catch {
      setError(t('errors.generic'));
    }
  };

  const onWorkspaceClick = (workspaceId: string) => {
    navigate({ to: '/workspaces/$workspaceId', params: { workspaceId } });
  };

  return {
    workspaces,
    isLoading,
    isPending,
    error,
    startNewWorkspaceOnboarding,
    onWorkspaceClick,
  };
}

export type WorkspacesPageModel = ReturnType<typeof useWorkspacesPageModel>;
