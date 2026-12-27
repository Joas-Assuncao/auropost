import { createLazyFileRoute } from '@tanstack/react-router';
import { WorkspaceEditPage } from '@pages/workspace-edit';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/edit')({
  component: WorkspaceEditPage,
});
