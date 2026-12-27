import { useWorkspacesPageModel } from './model';
import { WorkspacesView } from './view';

export function WorkspacesPage() {
  const model = useWorkspacesPageModel();
  return <WorkspacesView {...model} />;
}
