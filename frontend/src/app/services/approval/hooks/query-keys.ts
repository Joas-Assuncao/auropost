export const APPROVAL_QUERY_KEYS = {
  approvers: (scheduleId: string) => ['approval', 'approvers', scheduleId] as const,
  events: (scheduleId: string) => ['approval', 'events', scheduleId] as const,
};
