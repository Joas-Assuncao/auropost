import { useQuery } from '@tanstack/react-query';

import { approvalService } from '@services/approval';
import { APPROVAL_QUERY_KEYS } from './query-keys';

export function useApproversList(scheduleId: string) {
  const query = useQuery({
    queryKey: APPROVAL_QUERY_KEYS.approvers(scheduleId),
    queryFn: () => approvalService.listApprovers(scheduleId),
    enabled: !!scheduleId,
  });

  return {
    approvers: query.data?.approvers ?? [],
    isLoading: query.isLoading,
  };
}
