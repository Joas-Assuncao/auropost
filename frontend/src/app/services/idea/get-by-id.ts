import { httpClient } from '@services/http-client';
import type { IIdea } from '@app/entities/idea.entity';
import { mapIdea } from './mappers';

export async function getIdeaById(ideaId: string): Promise<IIdea> {
  const { data } = await httpClient.get(`/ideas/${ideaId}`);
  return mapIdea(data);
}
