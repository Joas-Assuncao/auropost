import { useParams } from '@tanstack/react-router';
import { useWorkspaceContentsPageModel } from './model';
import { WorkspaceContentsView } from './view';

export function WorkspaceContentsPage() {
  const { workspaceId } = useParams({ from: '/_authenticated/workspaces/$workspaceId/contents/' });
  const model = useWorkspaceContentsPageModel(workspaceId);
  return <WorkspaceContentsView {...model} />;
}
