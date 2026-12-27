import { useCallback, useState } from 'react';
import type { ContentImage } from '@services/content/types';

export interface ImageCarouselModel {
  images: ContentImage[];
  selectedId: string | null;
  toggleImage: (id: string) => void;
  hasUnsavedChanges: boolean;
  onSave: () => void;
  isSaving: boolean;
  isSaved: boolean;
}

export function useImageCarouselModel(
  images: ContentImage[],
  onSaveSelection: (selectedIds: string[]) => Promise<void>,
): ImageCarouselModel {
  const initialSelectedId = images.find((img) => img.selected)?.id ?? null;
  const [selectedId, setSelectedId] = useState<string | null>(initialSelectedId);
  const [isSaving, setIsSaving] = useState(false);
  const [isSaved, setIsSaved] = useState(false);

  const hasUnsavedChanges = selectedId !== initialSelectedId;

  const toggleImage = useCallback((id: string) => {
    setIsSaved(false);
    setSelectedId((prev) => (prev === id ? null : id));
  }, []);

  const onSave = useCallback(async () => {
    setIsSaving(true);
    try {
      await onSaveSelection(selectedId ? [selectedId] : []);
      setIsSaved(true);
    } finally {
      setIsSaving(false);
    }
  }, [selectedId, onSaveSelection]);

  return { images, selectedId, toggleImage, hasUnsavedChanges, onSave, isSaving, isSaved };
}
