import { useState, useEffect } from 'react';
import { useSelectedWorkspace } from '@services/workspace/hooks/use-selected-workspace';
import { useIdeas } from '@services/idea/hooks/use-ideas';
import { useUpdateIdeaStatus, useDeleteIdea } from '@services/idea/hooks/use-idea-mutations';
import type { IIdea, IdeaStatus, IGetIdeasParams } from '@app/entities/idea.entity';

export function useIdeaBankModel() {
  const { selectedWorkspaceId } = useSelectedWorkspace();

  const [filters, setFilters] = useState<IGetIdeasParams>({
    workspaceId: selectedWorkspaceId ?? '',
  });

  // Keep workspaceId in sync with global selection
  useEffect(() => {
    if (selectedWorkspaceId) {
      setFilters((prev) => ({ ...prev, workspaceId: selectedWorkspaceId }));
    }
  }, [selectedWorkspaceId]);

  const { ideas, isLoading, fetchNextPage, hasNextPage, isFetchingNextPage } = useIdeas(filters);

  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingIdea, setEditingIdea] = useState<IIdea | undefined>(undefined);

  const { mutate: updateStatus } = useUpdateIdeaStatus();
  const { mutate: deleteIdea } = useDeleteIdea();

  const onOpenCreate = () => {
    setEditingIdea(undefined);
    setIsFormOpen(true);
  };

  const onOpenEdit = (idea: IIdea) => {
    setEditingIdea(idea);
    setIsFormOpen(true);
  };

  const onCloseForm = () => {
    setIsFormOpen(false);
    setEditingIdea(undefined);
  };

  const handleStatusChange = (ideaId: string, status: IdeaStatus) => {
    updateStatus({ id: ideaId, status });
  };

  const handleDelete = (ideaId: string) => {
    deleteIdea(ideaId);
  };

  const handleFiltersChange = (newFilters: IGetIdeasParams) => {
    setFilters(newFilters);
  };

  return {
    ideas,
    isLoading,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
    isFormOpen,
    editingIdea,
    onOpenCreate,
    onOpenEdit,
    onCloseForm,
    handleStatusChange,
    handleDelete,
    selectedWorkspaceId,
    filters,
    handleFiltersChange,
  };
}

export type IdeaBankModel = ReturnType<typeof useIdeaBankModel>;
