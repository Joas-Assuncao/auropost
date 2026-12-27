import { createLazyFileRoute } from '@tanstack/react-router';
import { PlanningPage } from '@pages/planning';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/planning')({
  component: PlanningPage,
});
