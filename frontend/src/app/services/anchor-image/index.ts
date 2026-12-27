import { httpClient } from '@services/http-client';

export interface AnchorUploadUrlResponse {
  upload_url: string;
  anchor_url: string;
}

export interface AnchorConfirmResponse {
  anchor_status: string;
}

export const anchorImageService = {
  getUploadUrl,
  confirmUpload,
  deleteAnchor,
};

async function getUploadUrl(workspaceId: string, contentType: string): Promise<AnchorUploadUrlResponse> {
  const { data } = await httpClient.post<AnchorUploadUrlResponse>('/media/anchor-upload-url', {
    workspace_id: workspaceId,
    content_type: contentType,
  });
  return data;
}

async function confirmUpload(workspaceId: string, anchorUrl: string): Promise<AnchorConfirmResponse> {
  const { data } = await httpClient.post<AnchorConfirmResponse>('/media/anchor-confirm', {
    workspace_id: workspaceId,
    anchor_url: anchorUrl,
  });
  return data;
}

async function deleteAnchor(workspaceId: string): Promise<void> {
  await httpClient.delete('/media/anchor', { data: { workspace_id: workspaceId } });
}
