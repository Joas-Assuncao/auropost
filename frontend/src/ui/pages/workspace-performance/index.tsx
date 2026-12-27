import { useParams } from '@tanstack/react-router';
import { useWorkspacePerformancePageModel } from './model';
import { WorkspacePerformanceView } from './view';

export function WorkspacePerformancePage() {
  const { workspaceId } = useParams({ from: '/_authenticated/workspaces/$workspaceId/performance' });
  const model = useWorkspacePerformancePageModel(workspaceId);
  return <WorkspacePerformanceView {...model} />;
}
