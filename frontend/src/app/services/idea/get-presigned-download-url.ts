import { httpClient } from '@services/http-client';

export async function getPresignedDownloadUrl(
  ideaId: string,
  fileId: string,
): Promise<{ downloadUrl: string }> {
  const { data } = await httpClient.get<{ download_url: string }>(
    `/ideas/${ideaId}/reference-files/${fileId}/download-url`,
  );
  return { downloadUrl: data.download_url };
}
