import { createLazyFileRoute } from '@tanstack/react-router';
import { WorkspacePerformancePage } from '@pages/workspace-performance';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/performance')({
  component: WorkspacePerformancePage,
});
