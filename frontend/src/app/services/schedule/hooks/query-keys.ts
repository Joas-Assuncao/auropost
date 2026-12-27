export const SCHEDULE_QUERY_KEYS = {
  detail: (id: string) => ['schedule', 'detail', id] as const,
  listByWorkspace: (workspaceId: string) => ['schedule', 'list', workspaceId] as const,
} as const;
