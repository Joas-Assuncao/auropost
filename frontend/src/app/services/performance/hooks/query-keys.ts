export const PERFORMANCE_QUERY_KEYS = {
  overview: (workspaceId: string) => ['performance', 'overview', workspaceId] as const,
} as const;
