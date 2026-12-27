export const ORGANIZATION_QUERY_KEYS = {
  all: ['organizations'] as const,
  me: () => [...ORGANIZATION_QUERY_KEYS.all, 'me'] as const,
  members: (orgId: string) => [...ORGANIZATION_QUERY_KEYS.all, orgId, 'members'] as const,
  invites: (orgId: string) => [...ORGANIZATION_QUERY_KEYS.all, orgId, 'invites'] as const,
  invitePreview: (token: string) => ['invite-preview', token] as const,
};
