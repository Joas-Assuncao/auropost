export const INTEGRATIONS_QUERY_KEYS = {
  all: (workspaceId: string) => ['integrations', workspaceId] as const,
} as const;
