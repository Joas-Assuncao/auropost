import { httpClient } from '@services/http-client';
import type { ICreateIdeaInput, IIdea } from '@app/entities/idea.entity';
import { mapIdea } from './mappers';

export async function createIdea(input: ICreateIdeaInput): Promise<IIdea> {
  const { data } = await httpClient.post('/ideas', {
    workspace_id: input.workspaceId,
    title: input.title,
    description: input.description,
    priority: input.priority,
    channel_suggestions: input.channelSuggestions,
    reference_url: input.referenceUrl,
  });
  return mapIdea(data);
}
