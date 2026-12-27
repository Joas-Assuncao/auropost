import { useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';

import { ideaService } from '@services/idea';
import type { IIdeaPresignedUrlResponse } from '@app/entities/idea.entity';
import { IDEA_QUERY_KEYS } from './query-keys';

// _workspaceId is part of the public API signature for future use / caller context
export function useIdeaFileUpload(ideaId: string, _workspaceId: string) {
  const queryClient = useQueryClient();
  const [isUploading, setIsUploading] = useState(false);

  async function uploadFile(file: File): Promise<IIdeaPresignedUrlResponse> {
    setIsUploading(true);
    try {
      const presigned = await ideaService.getPresignedUrl(ideaId, {
        fileName: file.name,
        fileType: file.type,
        fileSize: file.size,
      });

      const response = await fetch(presigned.uploadUrl, {
        method: 'PUT',
        headers: {
          'Content-Type': file.type,
        },
        body: file,
      });

      if (!response.ok) {
        throw new Error(`Upload failed with status ${response.status}`);
      }

      queryClient.invalidateQueries({ queryKey: IDEA_QUERY_KEYS.detail(ideaId) });

      return presigned;
    } finally {
      setIsUploading(false);
    }
  }

  return { uploadFile, isUploading };
}
