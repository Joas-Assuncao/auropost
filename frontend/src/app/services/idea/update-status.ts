import { httpClient } from '@services/http-client';
import type { IIdea, IUpdateIdeaStatusInput } from '@app/entities/idea.entity';
import { mapIdea } from './mappers';

export async function updateIdeaStatus(
  ideaId: string,
  input: IUpdateIdeaStatusInput,
): Promise<IIdea> {
  const { data } = await httpClient.patch(`/ideas/${ideaId}/status`, {
    status: input.status,
  });
  return mapIdea(data);
}
