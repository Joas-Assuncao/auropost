import { useNavigate } from '@tanstack/react-router';
import { useSchedule } from '@services/schedule/hooks/use-schedule';
import { useApproveSchedule } from '@services/schedule/hooks/use-approve-schedule';
import { useRejectSchedule } from '@services/schedule/hooks/use-reject-schedule';
import { useCancelSchedule } from '@services/schedule/hooks/use-cancel-schedule';
import { useReactivateSchedule } from '@services/schedule/hooks/use-reactivate-schedule';

export function useScheduleDetailsPageModel(workspaceId: string, scheduleId: string) {
  const { schedule, isLoading } = useSchedule(scheduleId);
  const approve = useApproveSchedule(workspaceId);
  const reject = useRejectSchedule(workspaceId);
  const cancel = useCancelSchedule(workspaceId);
  const reactivate = useReactivateSchedule(workspaceId);
  const navigate = useNavigate();

  const onApprove = () => approve.mutate(scheduleId);
  const onReject = () => reject.mutate(scheduleId);
  const onCancel = () => cancel.mutate(scheduleId);
  const onReactivate = () => reactivate.mutate(scheduleId);

  const onEditClick = () => {
    navigate({
      to: '/workspaces/$workspaceId/schedules/$scheduleId/edit',
      params: { workspaceId, scheduleId },
    });
  };

  const onBackClick = () => {
    navigate({
      to: '/workspaces/$workspaceId/schedules',
      params: { workspaceId },
    });
  };

  const status = schedule?.status;
  const canApproveOrReject = status === 'pending_approval';
  const canEdit = status === 'pending_approval' || status === 'scheduled';
  const canCancel = status !== undefined && !['published', 'canceled'].includes(status);
  const canReactivate = status === 'canceled' || status === 'failed';

  const isActing = approve.isPending || reject.isPending || cancel.isPending || reactivate.isPending;

  return {
    schedule,
    isLoading,
    canApproveOrReject,
    canEdit,
    canCancel,
    canReactivate,
    isActing,
    onApprove,
    onReject,
    onEditClick,
    onCancel,
    onReactivate,
    onBackClick,
  };
}

export type ScheduleDetailsPageModel = ReturnType<typeof useScheduleDetailsPageModel>;
