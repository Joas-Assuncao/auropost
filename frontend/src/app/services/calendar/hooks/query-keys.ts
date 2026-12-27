export const CALENDAR_QUERY_KEYS = {
  byMonth: (workspaceId: string, year: number, month: number) =>
    ['calendar', workspaceId, year, month] as const,
} as const;
