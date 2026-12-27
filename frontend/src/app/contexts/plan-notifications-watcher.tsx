import { useSelectedWorkspace } from '@services/workspace/hooks/use-selected-workspace';
import { usePlanNotifications } from '@services/planning/hooks/use-plan-notifications';

function Watcher({ workspaceId }: { workspaceId: string }) {
  usePlanNotifications(workspaceId);
  return null;
}

export function PlanNotificationsWatcher() {
  const { selectedWorkspaceId } = useSelectedWorkspace();
  if (!selectedWorkspaceId) return null;
  return <Watcher workspaceId={selectedWorkspaceId} />;
}
