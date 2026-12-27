import { createLazyFileRoute } from '@tanstack/react-router';
import { WorkspacesPage } from '@pages/workspaces';

export const Route = createLazyFileRoute('/_authenticated/workspaces/')({
  component: WorkspacesPage,
});
