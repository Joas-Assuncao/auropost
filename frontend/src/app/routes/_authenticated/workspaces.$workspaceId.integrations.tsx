import { createFileRoute } from '@tanstack/react-router';

interface IntegrationsSearch {
  connected?: 'instagram' | 'facebook' | 'linkedin' | 'twitter';
  error?: string;
}

export const Route = createFileRoute('/_authenticated/workspaces/$workspaceId/integrations')({
  validateSearch: (search: Record<string, unknown>): IntegrationsSearch => ({
    connected: search.connected as IntegrationsSearch['connected'],
    error: typeof search.error === 'string' ? search.error : undefined,
  }),
});
