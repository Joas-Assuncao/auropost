import { useParams } from '@tanstack/react-router';
import { useWorkspaceIntegrationsPageModel } from './model';
import { WorkspaceIntegrationsView } from './view';

export function WorkspaceIntegrationsPage() {
  const { workspaceId } = useParams({ from: '/_authenticated/workspaces/$workspaceId/integrations' });
  const model = useWorkspaceIntegrationsPageModel(workspaceId);
  return <WorkspaceIntegrationsView {...model} />;
}
