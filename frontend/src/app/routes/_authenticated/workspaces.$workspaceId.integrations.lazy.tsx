import { createLazyFileRoute } from '@tanstack/react-router';
import { WorkspaceIntegrationsPage } from '@pages/workspace-integrations';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/integrations')({
  component: WorkspaceIntegrationsPage,
});
