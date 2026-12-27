import { httpClient } from '@services/http-client';
import type { IIdea, IUpdateIdeaInput } from '@app/entities/idea.entity';
import { mapIdea } from './mappers';

export async function updateIdea(ideaId: string, input: IUpdateIdeaInput): Promise<IIdea> {
  const { data } = await httpClient.patch(`/ideas/${ideaId}`, {
    title: input.title,
    description: input.description,
    priority: input.priority,
    channel_suggestions: input.channelSuggestions,
    reference_url: input.referenceUrl,
  });
  return mapIdea(data);
}
