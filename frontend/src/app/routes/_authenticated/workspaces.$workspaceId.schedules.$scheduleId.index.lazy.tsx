import { createLazyFileRoute } from '@tanstack/react-router';
import { ScheduleDetailsPage } from '@pages/schedule-details';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/schedules/$scheduleId/')({
  component: ScheduleDetailsPage,
});
