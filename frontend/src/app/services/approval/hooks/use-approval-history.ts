import { useQuery } from '@tanstack/react-query';

import { approvalService } from '@services/approval';
import { APPROVAL_QUERY_KEYS } from './query-keys';

export function useApprovalHistory(scheduleId: string) {
  const query = useQuery({
    queryKey: APPROVAL_QUERY_KEYS.events(scheduleId),
    queryFn: () => approvalService.listEvents(scheduleId),
    enabled: !!scheduleId,
  });

  return {
    events: query.data?.events ?? [],
    isLoading: query.isLoading,
  };
}
