export const WORKSPACE_QUERY_KEYS = {
  all: ['workspaces'] as const,
  detail: (id: string) => ['workspaces', id] as const,
} as const;
