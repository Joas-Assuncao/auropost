import { useCallback, useEffect, useMemo, useState } from 'react';
import { useNavigate } from '@tanstack/react-router';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useTranslation } from 'react-i18next';
import { useGenerateContent } from '@services/content/hooks/use-generate-content';
import { useContent } from '@services/content/hooks/use-content';
import { useUpdateImages } from '@services/content/hooks/use-update-images';
import { useImageModels } from '@services/content/hooks/use-image-models';
import { useSelectedWorkspace } from '@services/workspace/hooks/use-selected-workspace';
import { useAuth } from '@services/auth/hooks/use-auth';
import { usePendingContent } from '@app/contexts/use-pending-content';
import { useApiErrorMessage } from '@lib/api-error';
import type { IIdeaGenerationContext } from '@app/entities/idea.entity';
import { createContentGenerateSchema, type ContentGenerateFormData } from './schema';

export function useContentGenerateModel() {
  const { t } = useTranslation('content');
  const getApiErrorMessage = useApiErrorMessage();
  const navigate = useNavigate();
  const { generate, isPending } = useGenerateContent();
  const { selectedWorkspaceId } = useSelectedWorkspace();
  const { user } = useAuth();
  const isInternalAdmin = !!user?.is_internal_admin;
  const { options: imageModelOptions } = useImageModels(isInternalAdmin);
  const { setPendingContent, clearPendingContent } = usePendingContent();
  const [contentId, setContentId] = useState<string | undefined>();
  const [error, setError] = useState<string | null>(null);
  const [medium, setMedium] = useState<'visual' | 'textual'>('visual');

  // Idea Bank Selector state
  const [isSelectorOpen, setIsSelectorOpen] = useState(false);
  const [ideaTemplate, setIdeaTemplate] = useState<IIdeaGenerationContext | null>(null);

  const schema = useMemo(() => createContentGenerateSchema(t as (key: string) => string), [t]);

  const form = useForm<ContentGenerateFormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      workspace_id: selectedWorkspaceId ?? '',
      topic: '',
      content_type: 'single',
      slide_count: 5,
      with_text: true,
      target_keywords: '',
      word_count: 1200,
      objective: 'newsletter',
      include_hero_image: false,
      duration_s: 30,
      storyboard: false,
      image_model: undefined,
    },
  });

  // Keep workspace_id in sync with global selection
  useEffect(() => {
    if (selectedWorkspaceId) {
      form.setValue('workspace_id', selectedWorkspaceId);
    }
  }, [selectedWorkspaceId, form]);

  const { content, isPolling, isComplete, hasFailed } = useContent(contentId);
  const { updateImages } = useUpdateImages(contentId ?? '');

  useEffect(() => {
    if (isComplete && contentId && selectedWorkspaceId) {
      clearPendingContent();
      navigate({
        to: '/workspaces/$workspaceId/contents/$contentId',
        params: { workspaceId: selectedWorkspaceId, contentId },
      });
    }
  }, [isComplete, contentId, selectedWorkspaceId, navigate, clearPendingContent]);

  const saveImageSelection = useCallback(
    async (selectedIds: string[]) => {
      if (!contentId) return;
      await updateImages({ selected_ids: selectedIds });
    },
    [contentId, updateImages],
  );

  const openIdeaSelector = () => setIsSelectorOpen(true);
  const closeIdeaSelector = () => setIsSelectorOpen(false);

  const handleIdeaSelect = (context: IIdeaGenerationContext) => {
    setIdeaTemplate(context);
    setIsSelectorOpen(false);
    form.setValue('topic', `${context.title} — ${context.description}`);
  };

  const clearIdeaTemplate = () => {
    setIdeaTemplate(null);
  };

  const onSubmit = form.handleSubmit(async (data) => {
    setError(null);
    setContentId(undefined);
    try {
      const result = await generate({
        workspace_id: data.workspace_id,
        topic: data.topic,
        content_type: data.content_type,
        slide_count: data.content_type === 'carousel' ? data.slide_count : undefined,
        with_text: data.content_type === 'carousel' ? data.with_text : undefined,
        target_keywords:
          data.content_type === 'blog_article' && data.target_keywords.trim()
            ? data.target_keywords.split(',').map((k) => k.trim()).filter(Boolean)
            : undefined,
        word_count: data.content_type === 'blog_article' ? data.word_count : undefined,
        objective: data.content_type === 'email_campaign' ? data.objective : undefined,
        include_hero_image: data.content_type === 'email_campaign' ? data.include_hero_image : undefined,
        duration_s: data.content_type === 'video_script' ? data.duration_s : undefined,
        storyboard: data.content_type === 'video_script' ? data.storyboard : undefined,
        image_model: isInternalAdmin && data.image_model ? data.image_model : undefined,
      });
      setContentId(result.content_id);
      setPendingContent(result.content_id);
    } catch (err) {
      setError(getApiErrorMessage(err));
    }
  });

  const onBackClick = () => {
    if (selectedWorkspaceId) {
      navigate({ to: '/workspaces/$workspaceId/contents', params: { workspaceId: selectedWorkspaceId } });
    } else {
      navigate({ to: '/workspaces' });
    }
  };

  return {
    form,
    onSubmit,
    onBackClick,
    medium,
    setMedium,
    isPending,
    isPolling,
    isComplete,
    hasFailed,
    content,
    error,
    saveImageSelection,
    selectedWorkspaceId,
    isInternalAdmin,
    imageModelOptions,
    isSelectorOpen,
    ideaTemplate,
    openIdeaSelector,
    closeIdeaSelector,
    handleIdeaSelect,
    clearIdeaTemplate,
  };
}

export type ContentGenerateModel = ReturnType<typeof useContentGenerateModel>;
