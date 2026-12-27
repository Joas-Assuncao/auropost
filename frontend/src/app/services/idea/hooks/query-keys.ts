import type { IGetIdeasParams } from '@app/entities/idea.entity';

export const IDEA_QUERY_KEYS = {
  all: ['ideas'] as const,
  list: (params: IGetIdeasParams) => ['ideas', 'list', params] as const,
  detail: (id: string) => ['ideas', 'detail', id] as const,
};
