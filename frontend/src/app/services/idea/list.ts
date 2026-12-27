import { httpClient } from '@services/http-client';
import type { IGetIdeasParams, IIdeaListResponse } from '@app/entities/idea.entity';
import { mapIdea } from './mappers';

export async function listIdeas(params: IGetIdeasParams): Promise<IIdeaListResponse> {
  const { data } = await httpClient.get('/ideas', {
    params: {
      workspace_id: params.workspaceId,
      status: params.status,
      priority: params.priority,
      channel: params.channel,
      search: params.search,
      cursor: params.cursor,
      limit: params.limit,
    },
  });
  return {
    ideas: (data.ideas ?? []).map(mapIdea),
    total: data.total ?? 0,
    next_cursor: data.next_cursor ?? null,
    has_more: data.has_more ?? false,
  };
}
