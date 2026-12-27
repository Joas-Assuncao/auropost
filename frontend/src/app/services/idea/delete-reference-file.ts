import { httpClient } from '@services/http-client';

export async function deleteReferenceFile(ideaId: string, fileId: string): Promise<void> {
  await httpClient.delete(`/ideas/${ideaId}/reference-files/${fileId}`);
}
