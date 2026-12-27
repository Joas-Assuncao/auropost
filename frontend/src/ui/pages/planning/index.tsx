import { useParams } from '@tanstack/react-router';
import { usePlanningPageModel } from './model';
import { PlanningPageView } from './view';

export function PlanningPage() {
  const { workspaceId } = useParams({ strict: false }) as { workspaceId: string };
  const model = usePlanningPageModel(workspaceId);
  return <PlanningPageView model={model} />;
}
