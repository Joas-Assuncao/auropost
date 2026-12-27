export const PLANNING_QUERY_KEYS = {
  listByWorkspace: (workspaceId: string) => ['planning', 'list', workspaceId] as const,
  detail: (planId: string) => ['planning', 'detail', planId] as const,
  unseen: (workspaceId: string) => ['planning', 'unseen', workspaceId] as const,
} as const;
