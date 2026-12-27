export const CONTENT_QUERY_KEYS = {
  detail: (id: string) => ['content', 'detail', id] as const,
  listByWorkspace: (workspaceId: string) => ['content', 'list', workspaceId] as const,
  imageModels: ['content', 'image-models'] as const,
} as const;
