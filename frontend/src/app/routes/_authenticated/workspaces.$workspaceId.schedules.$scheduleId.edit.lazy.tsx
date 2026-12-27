import { createLazyFileRoute } from '@tanstack/react-router';
import { ScheduleEditPage } from '@pages/schedule-edit';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/schedules/$scheduleId/edit')({
  component: ScheduleEditPage,
});
