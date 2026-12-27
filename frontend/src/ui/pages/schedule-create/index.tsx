import { useParams } from '@tanstack/react-router';
import { useScheduleCreatePageModel } from './model';
import { ScheduleCreateView } from './view';

export function ScheduleCreatePage() {
  const { workspaceId } = useParams({
    from: '/_authenticated/workspaces/$workspaceId/schedules/new',
  });
  const model = useScheduleCreatePageModel(workspaceId);
  return <ScheduleCreateView {...model} />;
}
