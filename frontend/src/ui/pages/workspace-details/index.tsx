import { useParams } from '@tanstack/react-router';
import { useWorkspaceDetailsPageModel } from './model';
import { WorkspaceDetailsView } from './view';

export function WorkspaceDetailsPage() {
  const { workspaceId } = useParams({ from: '/_authenticated/workspaces/$workspaceId/' });
  const model = useWorkspaceDetailsPageModel(workspaceId);
  return <WorkspaceDetailsView {...model} />;
}
