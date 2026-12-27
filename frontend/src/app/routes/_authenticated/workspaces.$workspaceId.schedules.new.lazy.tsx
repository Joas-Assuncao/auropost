import { createLazyFileRoute } from '@tanstack/react-router';
import { ScheduleCreatePage } from '@pages/schedule-create';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/schedules/new')({
  component: ScheduleCreatePage,
});
