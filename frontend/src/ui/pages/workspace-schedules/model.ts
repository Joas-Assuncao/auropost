import { useNavigate } from '@tanstack/react-router';
import { useListSchedules } from '@services/schedule/hooks/use-list-schedules';
import type { ScheduleListItem } from '@services/schedule/types';

export function useWorkspaceSchedulesPageModel(workspaceId: string) {
  const { schedules, isLoading, error } = useListSchedules(workspaceId);
  const navigate = useNavigate();

  const onScheduleClick = (scheduleId: string) => {
    navigate({
      to: '/workspaces/$workspaceId/schedules/$scheduleId',
      params: { workspaceId, scheduleId },
    });
  };

  const onCreateClick = () => {
    navigate({
      to: '/workspaces/$workspaceId/schedules/new',
      params: { workspaceId },
    });
  };

  const onBackClick = () => {
    navigate({ to: '/workspaces/$workspaceId', params: { workspaceId } });
  };

  return {
    schedules,
    isLoading,
    error,
    onScheduleClick,
    onCreateClick,
    onBackClick,
  };
}

export type WorkspaceSchedulesPageModel = ReturnType<typeof useWorkspaceSchedulesPageModel>;
export type { ScheduleListItem };
