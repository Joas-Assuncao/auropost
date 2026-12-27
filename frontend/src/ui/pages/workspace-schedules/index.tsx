import { useParams } from '@tanstack/react-router';
import { useWorkspaceSchedulesPageModel } from './model';
import { WorkspaceSchedulesView } from './view';

export function WorkspaceSchedulesPage() {
  const { workspaceId } = useParams({
    from: '/_authenticated/workspaces/$workspaceId/schedules/',
  });
  const model = useWorkspaceSchedulesPageModel(workspaceId);
  return <WorkspaceSchedulesView {...model} />;
}
