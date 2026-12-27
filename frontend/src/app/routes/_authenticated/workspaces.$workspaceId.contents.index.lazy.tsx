import { createLazyFileRoute } from '@tanstack/react-router';
import { WorkspaceContentsPage } from '@pages/workspace-contents';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/contents/')({
  component: WorkspaceContentsPage,
});
