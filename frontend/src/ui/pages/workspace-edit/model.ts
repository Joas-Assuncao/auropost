import { useMemo, useState, useEffect } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useTranslation } from 'react-i18next';
import { useNavigate } from '@tanstack/react-router';
import { useWorkspace } from '@services/workspace/hooks/use-workspace';
import { useUpdateWorkspace } from '@services/workspace/hooks/use-update-workspace';
import { updateWorkspaceSchema, INDUSTRY_OPTIONS, type WorkspaceEditFormData } from './schema';

export function useWorkspaceEditPageModel(workspaceId: string) {
  const { t } = useTranslation('workspaces');
  const { workspace, isLoading, refetch: refetchWorkspace } = useWorkspace(workspaceId);
  const { update, isPending } = useUpdateWorkspace(workspaceId);
  const navigate = useNavigate();
  const [error, setError] = useState<string | null>(null);

  const schema = useMemo(() => updateWorkspaceSchema(t as (key: string) => string), [t]);

  const form = useForm<WorkspaceEditFormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: '',
      industry: 'other' as WorkspaceEditFormData['industry'],
      business_description: '',
      products_services: '',
      competitors: '',
      positioning: '',
      visual_style: '',
      visual_identity: '',
      voice_tones: [],
      approved_vocabulary: [],
      forbidden_terms: [],
    },
  });

  useEffect(() => {
    if (workspace) {
      form.reset({
        name: workspace.name,
        industry: workspace.industry as WorkspaceEditFormData['industry'],
        business_description: workspace.onboarding?.business_description ?? '',
        products_services: workspace.onboarding?.products_services ?? '',
        competitors: workspace.onboarding?.competitors ?? '',
        positioning: workspace.onboarding?.positioning ?? '',
        visual_style: workspace.onboarding?.visual_style ?? '',
        visual_identity: workspace.onboarding?.visual_identity ?? '',
        voice_tones: workspace.onboarding?.voice_tones ?? [],
        approved_vocabulary: workspace.onboarding?.approved_vocabulary ?? [],
        forbidden_terms: workspace.onboarding?.forbidden_terms ?? [],
      });
    }
  }, [workspace, form]);

  const onSubmit = form.handleSubmit(async (data) => {
    setError(null);
    try {
      await update(data);
      navigate({ to: '/workspaces/$workspaceId', params: { workspaceId } });
    } catch {
      setError(t('edit.errors.generic'));
    }
  });

  const onCancelClick = () => {
    navigate({ to: '/workspaces/$workspaceId', params: { workspaceId } });
  };

  return {
    workspace,
    isLoading,
    form,
    onSubmit,
    isPending,
    error,
    onCancelClick,
    INDUSTRY_OPTIONS,
    refetchWorkspace,
  };
}

export type WorkspaceEditPageModel = ReturnType<typeof useWorkspaceEditPageModel>;
