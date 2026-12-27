import { useParams } from '@tanstack/react-router';
import { useScheduleDetailsPageModel } from './model';
import { ScheduleDetailsView } from './view';

export function ScheduleDetailsPage() {
  const { workspaceId, scheduleId } = useParams({
    from: '/_authenticated/workspaces/$workspaceId/schedules/$scheduleId/',
  });
  const model = useScheduleDetailsPageModel(workspaceId, scheduleId);
  return <ScheduleDetailsView {...model} scheduleId={scheduleId} />;
}
