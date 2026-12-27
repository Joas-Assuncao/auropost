import { createLazyFileRoute } from '@tanstack/react-router';
import { WorkspaceDetailsPage } from '@pages/workspace-details';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/')({
  component: WorkspaceDetailsPage,
});
