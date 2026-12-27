import { createLazyFileRoute } from '@tanstack/react-router';
import { WorkspaceSchedulesPage } from '@pages/workspace-schedules';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/schedules/')({
  component: WorkspaceSchedulesPage,
});
