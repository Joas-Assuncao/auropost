import { httpClient } from '@services/http-client';
import type {
  Content,
  ContentListResponse,
  GenerateContentRequest,
  GenerateContentResponse,
  ImageModelsListResponse,
  MarkReadyResponse,
  RegenerateImagesRequest,
  RegenerateImagesResponse,
  RetryImagesResponse,
  UpdateContentRequest,
  UpdateContentResponse,
  UpdateImagesRequest,
  UpdateImagesResponse,
} from './types';

export type ExportFormat = 'md' | 'txt' | 'html';

export interface ExportedContent {
  blob: Blob;
  filename: string;
}

export const contentService = {
  startGeneration,
  getContent,
  listByWorkspace,
  markReady,
  updateContent,
  updateImages,
  regenerateImages,
  retryImages,
  deleteContent,
  exportContent,
  listImageModels,
};

async function startGeneration(params: GenerateContentRequest): Promise<GenerateContentResponse> {
  const { data } = await httpClient.post<GenerateContentResponse>('/content/generate', params);
  return data;
}

async function getContent(contentId: string): Promise<Content> {
  const { data } = await httpClient.get<Content>(`/content/${contentId}`);
  return data;
}

async function listByWorkspace(
  workspaceId: string,
  params?: { cursor?: string; limit?: number },
): Promise<ContentListResponse> {
  const { data } = await httpClient.get<ContentListResponse>(`/workspaces/${workspaceId}/contents`, {
    params: { cursor: params?.cursor, limit: params?.limit },
  });
  return data;
}

async function markReady(contentId: string): Promise<MarkReadyResponse> {
  const { data } = await httpClient.patch<MarkReadyResponse>(`/content/${contentId}/ready`);
  return data;
}

async function updateContent(contentId: string, params: UpdateContentRequest): Promise<UpdateContentResponse> {
  const { data } = await httpClient.patch<UpdateContentResponse>(`/content/${contentId}`, params);
  return data;
}

async function updateImages(contentId: string, params: UpdateImagesRequest): Promise<UpdateImagesResponse> {
  const { data } = await httpClient.patch<UpdateImagesResponse>(`/content/${contentId}/images`, params);
  return data;
}

async function regenerateImages(
  contentId: string,
  params: RegenerateImagesRequest,
): Promise<RegenerateImagesResponse> {
  const { data } = await httpClient.post<RegenerateImagesResponse>(
    `/content/${contentId}/images/regenerate`,
    params,
  );
  return data;
}

async function retryImages(contentId: string): Promise<RetryImagesResponse> {
  const { data } = await httpClient.post<RetryImagesResponse>(
    `/content/${contentId}/images/retry`,
  );
  return data;
}

async function deleteContent(contentId: string): Promise<void> {
  await httpClient.delete(`/content/${contentId}`);
}

async function listImageModels(): Promise<ImageModelsListResponse> {
  const { data } = await httpClient.get<ImageModelsListResponse>('/content/image-models');
  return data;
}

async function exportContent(contentId: string, format: ExportFormat): Promise<ExportedContent> {
  const response = await httpClient.get(`/content/${contentId}/export`, {
    params: { format },
    responseType: 'blob',
  });

  const disposition: string | undefined = response.headers['content-disposition'];
  const filenameMatch = disposition ? /filename="([^"]+)"/.exec(disposition) : null;
  const filename = filenameMatch ? filenameMatch[1] : `${contentId}.${format}`;

  return { blob: response.data as Blob, filename };
}
