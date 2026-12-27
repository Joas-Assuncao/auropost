import { useParams } from '@tanstack/react-router';
import { useScheduleEditPageModel } from './model';
import { ScheduleEditView } from './view';

export function ScheduleEditPage() {
  const { workspaceId, scheduleId } = useParams({
    from: '/_authenticated/workspaces/$workspaceId/schedules/$scheduleId/edit',
  });
  const model = useScheduleEditPageModel(workspaceId, scheduleId);
  return <ScheduleEditView {...model} />;
}
