import { useParams } from '@tanstack/react-router';
import { useWorkspaceEditPageModel } from './model';
import { WorkspaceEditView } from './view';

export function WorkspaceEditPage() {
  const { workspaceId } = useParams({ from: '/_authenticated/workspaces/$workspaceId/edit' });
  const model = useWorkspaceEditPageModel(workspaceId);
  return <WorkspaceEditView {...model} />;
}
