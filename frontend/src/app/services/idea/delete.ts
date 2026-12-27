import { httpClient } from '@services/http-client';

export async function deleteIdea(ideaId: string): Promise<void> {
  await httpClient.delete(`/ideas/${ideaId}`);
}
