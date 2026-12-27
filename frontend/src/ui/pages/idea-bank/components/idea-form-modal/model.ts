import { useMemo, useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useTranslation } from 'react-i18next';
import { useQueryClient } from '@tanstack/react-query';
import { useCreateIdea, useUpdateIdea } from '@services/idea/hooks/use-idea-mutations';
import { useSelectedWorkspace } from '@services/workspace/hooks/use-selected-workspace';
import { ideaService } from '@services/idea';
import type { IIdea, IIdeaReferenceFile } from '@app/entities/idea.entity';
import { createIdeaFormSchema, type IdeaFormData } from './schema';
import { IDEA_QUERY_KEYS } from '@services/idea/hooks/query-keys';

const ALLOWED_TYPES = ['image/png', 'image/jpeg', 'application/pdf'];
const MAX_SIZE = 10 * 1024 * 1024; // 10 MB

interface UseIdeaFormModelProps {
  idea?: IIdea;
  onClose: () => void;
}

export function useIdeaFormModel({ idea, onClose }: UseIdeaFormModelProps) {
  const { t } = useTranslation('idea-bank');
  const { selectedWorkspaceId } = useSelectedWorkspace();
  const queryClient = useQueryClient();
  const isEditing = !!idea;

  const [pendingFiles, setPendingFiles] = useState<File[]>([]);
  const [uploadedFiles, setUploadedFiles] = useState<IIdeaReferenceFile[]>(
    idea?.referenceFiles ?? [],
  );
  const [isUploadingFile, setIsUploadingFile] = useState(false);
  const [uploadingFileNames, setUploadingFileNames] = useState<Set<string>>(new Set());
  const [fileError, setFileError] = useState<string | null>(null);

  const schema = useMemo(
    () => createIdeaFormSchema(t as (key: string) => string),
    [t],
  );

  const form = useForm<IdeaFormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      title: idea?.title ?? '',
      description: idea?.description ?? '',
      priority: idea?.priority ?? 'medium',
      channelSuggestions: idea?.channelSuggestions ?? [],
      referenceUrl: idea?.referenceUrl ?? '',
    },
  });

  const { mutateAsync: createIdea, isPending: isCreating } = useCreateIdea();
  const { mutateAsync: updateIdea, isPending: isUpdating } = useUpdateIdea();

  const isSubmitting = isCreating || isUpdating || isUploadingFile;
  const totalFileCount = pendingFiles.length + uploadedFiles.length;

  const markUploading = (name: string) =>
    setUploadingFileNames((prev) => new Set(prev).add(name));

  const unmarkUploading = (name: string) =>
    setUploadingFileNames((prev) => {
      const next = new Set(prev);
      next.delete(name);
      return next;
    });

  async function uploadFileToS3(
    ideaId: string,
    file: File,
  ): Promise<IIdeaReferenceFile | null> {
    markUploading(file.name);
    try {
      const presigned = await ideaService.getPresignedUrl(ideaId, {
        fileName: file.name,
        fileType: file.type,
        fileSize: file.size,
      });

      const response = await fetch(presigned.uploadUrl, {
        method: 'PUT',
        headers: { 'Content-Type': file.type },
        body: file,
      });

      if (!response.ok) throw new Error(`Upload failed: ${response.status}`);

      return {
        id: presigned.fileId,
        ideaId,
        fileName: file.name,
        fileType: file.type,
        fileSize: file.size,
        s3Key: presigned.s3Key,
        s3Bucket: presigned.s3Bucket,
        createdAt: new Date().toISOString(),
      };
    } finally {
      unmarkUploading(file.name);
    }
  }

  const validateFiles = (files: File[]): File[] => {
    setFileError(null);
    const remaining = 5 - totalFileCount;
    if (remaining <= 0) return [];

    const valid: File[] = [];
    let hasTypeError = false;
    let hasSizeError = false;

    for (const file of files) {
      if (!ALLOWED_TYPES.includes(file.type)) {
        hasTypeError = true;
        continue;
      }
      if (file.size > MAX_SIZE) {
        hasSizeError = true;
        continue;
      }
      valid.push(file);
    }

    if (valid.length === 0) {
      if (hasTypeError) setFileError(t('form.files.typeError'));
      else if (hasSizeError) setFileError(t('form.files.sizeError'));
    }

    return valid.slice(0, remaining);
  };

  const handleFilesAdded = async (files: File[]) => {
    const valid = validateFiles(files);
    if (valid.length === 0) return;

    if (isEditing && idea) {
      setIsUploadingFile(true);
      try {
        const results = await Promise.all(valid.map((f) => uploadFileToS3(idea.id, f)));
        const uploaded = results.filter(Boolean) as IIdeaReferenceFile[];
        setUploadedFiles((prev) => [...prev, ...uploaded]);
        queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.detail(idea.id) });
        queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.all });
      } finally {
        setIsUploadingFile(false);
      }
    } else {
      setPendingFiles((prev) => [...prev, ...valid]);
    }
  };

  const handleRemovePending = (index: number) => {
    setPendingFiles((prev) => prev.filter((_, i) => i !== index));
  };

  const handleRemoveUploaded = async (fileId: string) => {
    if (!idea) return;
    try {
      await ideaService.deleteReferenceFile(idea.id, fileId);
      setUploadedFiles((prev) => prev.filter((f) => f.id !== fileId));
      queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.all });
    } catch {
      // best-effort deletion
    }
  };

  const onSubmit = form.handleSubmit(async (data) => {
    if (isEditing && idea) {
      await updateIdea({
        id: idea.id,
        data: {
          title: data.title,
          description: data.description,
          priority: data.priority,
          channelSuggestions: data.channelSuggestions ?? [],
          referenceUrl: data.referenceUrl ?? null,
        },
      });
    } else {
      const newIdea = await createIdea({
        workspaceId: selectedWorkspaceId ?? '',
        title: data.title,
        description: data.description,
        priority: data.priority,
        channelSuggestions: data.channelSuggestions ?? [],
        referenceUrl: data.referenceUrl ?? null,
      });

      if (pendingFiles.length > 0) {
        setIsUploadingFile(true);
        try {
          await Promise.all(pendingFiles.map((f) => uploadFileToS3(newIdea.id, f)));
          queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.all });
        } finally {
          setIsUploadingFile(false);
        }
      }
    }
    onClose();
  });

  return {
    form,
    isEditing,
    isSubmitting,
    onSubmit,
    pendingFiles,
    uploadedFiles,
    isUploadingFile,
    uploadingFileNames,
    fileError,
    totalFileCount,
    handleFilesAdded,
    handleRemovePending,
    handleRemoveUploaded,
  };
}

export type IdeaFormModalModel = ReturnType<typeof useIdeaFormModel>;
