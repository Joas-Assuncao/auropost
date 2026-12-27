import { useCallback, useEffect, useState } from 'react';
import { useNavigate } from '@tanstack/react-router';
import { useContent } from '@services/content/hooks/use-content';
import { useMarkReady } from '@services/content/hooks/use-mark-ready';
import { useUpdateContent } from '@services/content/hooks/use-update-content';
import { useUpdateImages } from '@services/content/hooks/use-update-images';
import { useRegenerateImages } from '@services/content/hooks/use-regenerate-images';
import { useRetryImages } from '@services/content/hooks/use-retry-images';
import { useExportContent } from '@services/content/hooks/use-export-content';
import { useImageModels } from '@services/content/hooks/use-image-models';
import { useAuth } from '@services/auth/hooks/use-auth';
import type { ExportFormat } from '@services/content';

export function useContentDetailsPageModel(workspaceId: string, contentId: string) {
  const { content, isLoading, hasFailed, isPolling } = useContent(contentId);
  const { mutate: markReady, isPending: isMarkingReady } = useMarkReady(workspaceId);
  const { mutateAsync: updateContent, isPending: isSavingEdit } = useUpdateContent(workspaceId);
  const { updateImages, isSaving: isSavingImages } = useUpdateImages(contentId);
  const { regenerateImages, isRegenerating } = useRegenerateImages(contentId);
  const { retryImages, isRetrying } = useRetryImages(contentId);
  const { exportContent, isExporting } = useExportContent(contentId);
  const { user } = useAuth();
  const isInternalAdmin = !!user?.is_internal_admin;
  const { options: imageModelOptions } = useImageModels(isInternalAdmin);
  const [regenImageModel, setRegenImageModel] = useState('');
  const navigate = useNavigate();
  const [exportError, setExportError] = useState<string | null>(null);

  const [isEditing, setIsEditing] = useState(false);
  const [editTitle, setEditTitle] = useState('');
  const [editCaption, setEditCaption] = useState('');
  const [editError, setEditError] = useState<string | null>(null);
  const [isRegenPanelOpen, setIsRegenPanelOpen] = useState(false);
  const [regenInstructions, setRegenInstructions] = useState('');
  const [regenError, setRegenError] = useState<string | null>(null);
  const [selectedSubjectIndex, setSelectedSubjectIndex] = useState(0);
  const [markReadyError, setMarkReadyError] = useState<string | null>(null);

  useEffect(() => {
    if (content && !isEditing) {
      setEditTitle(content.title);
      setEditCaption(content.caption);
    }
  }, [content, isEditing]);

  useEffect(() => {
    setSelectedSubjectIndex(0);
  }, [content?.id]);

  const isReady = content?.status === 'ready';
  const canMarkReady =
    !!content &&
    ['draft', 'review', 'approved'].includes(content.status) &&
    !isMarkingReady &&
    !isSavingEdit &&
    !isEditing;
  const canSchedule =
    !!content &&
    ['draft', 'review', 'approved', 'ready'].includes(content.status) &&
    !isEditing;

  const UNEDITABLE_STATUSES = ['generating', 'archived'];
  const canEdit =
    !!content &&
    !UNEDITABLE_STATUSES.includes(content.status) &&
    !isEditing;

  const getSelectedSubjectPayload = (): { subject: string } | undefined => {
    if (!content || content.content_type !== 'email_campaign') return undefined;
    const variants = content.doc_metadata?.subject_variants ?? [];
    if (variants.length === 0) return undefined;
    const options = [content.doc_metadata?.subject ?? content.title, ...variants];
    return { subject: options[selectedSubjectIndex] ?? options[0] };
  };

  const onMarkReady = async () => {
    setMarkReadyError(null);
    const subjectPayload = getSelectedSubjectPayload();

    if (subjectPayload) {
      try {
        await updateContent({ contentId, payload: subjectPayload });
      } catch {
        setMarkReadyError('mark_ready_failed');
        return;
      }
    }

    markReady(contentId);
  };

  const onSelectSubject = (index: number) => {
    setSelectedSubjectIndex(index);
  };

  const onRetry = async () => {
    try {
      await retryImages();
    } catch {
      // Conteúdo anterior à persistência do payload não pode ser retomado: recomeça do zero.
      navigate({ to: '/content/generate' });
    }
  };

  const onBackClick = () => {
    navigate({
      to: '/workspaces/$workspaceId/contents',
      params: { workspaceId },
    });
  };

  const onScheduleClick = () => {
    navigate({
      to: '/workspaces/$workspaceId/schedules/new',
      params: { workspaceId },
    });
  };

  const onStartEdit = () => {
    if (!content) return;
    setEditTitle(content.title);
    setEditCaption(content.caption);
    setEditError(null);
    setIsEditing(true);
  };

  const onCancelEdit = () => {
    setIsEditing(false);
    setEditError(null);
  };

  const onSaveEdit = async () => {
    setEditError(null);
    try {
      await updateContent({
        contentId,
        payload: { title: editTitle, caption: editCaption, ...getSelectedSubjectPayload() },
      });
      setIsEditing(false);
    } catch {
      setEditError('save_failed');
    }
  };

  const saveImageSelection = useCallback(
    async (selectedIds: string[]) => {
      await updateImages({ selected_ids: selectedIds });
    },
    [updateImages],
  );

  const onOpenRegenPanel = () => {
    setRegenInstructions('');
    setRegenImageModel('');
    setRegenError(null);
    setIsRegenPanelOpen(true);
  };

  const onCancelRegen = () => {
    setIsRegenPanelOpen(false);
    setRegenError(null);
  };

  const onRegenerateImages = async () => {
    setRegenError(null);
    try {
      await regenerateImages({
        instructions: regenInstructions.trim() || undefined,
        image_model: isInternalAdmin && regenImageModel ? regenImageModel : undefined,
      });
      setIsRegenPanelOpen(false);
      setRegenInstructions('');
      setRegenImageModel('');
    } catch {
      setRegenError('regenerate_failed');
    }
  };

  const onExport = async (format: ExportFormat) => {
    setExportError(null);
    try {
      await exportContent(format);
    } catch {
      setExportError('export_failed');
    }
  };

  const selectedImages = content?.images.filter((img) => img.selected) ?? [];
  const allImages = content?.images ?? [];

  return {
    isExporting,
    exportError,
    onExport,
    content,
    isLoading,
    hasFailed,
    isPolling,
    isReady,
    canMarkReady,
    canSchedule,
    canEdit,
    isMarkingReady,
    isEditing,
    editTitle,
    editCaption,
    editError,
    isSavingEdit,
    isSavingImages,
    isRegenPanelOpen,
    regenInstructions,
    regenImageModel,
    isInternalAdmin,
    imageModelOptions,
    regenError,
    isRegenerating,
    isRetrying,
    selectedImages,
    allImages,
    selectedSubjectIndex,
    markReadyError,
    setEditTitle,
    setEditCaption,
    setRegenInstructions,
    setRegenImageModel,
    onMarkReady,
    onSelectSubject,
    onScheduleClick,
    onRetry,
    onBackClick,
    onStartEdit,
    onCancelEdit,
    onSaveEdit,
    saveImageSelection,
    onOpenRegenPanel,
    onCancelRegen,
    onRegenerateImages,
  };
}

export type ContentDetailsPageModel = ReturnType<typeof useContentDetailsPageModel>;
