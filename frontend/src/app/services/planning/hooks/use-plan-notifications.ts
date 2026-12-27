import { useEffect } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from '@tanstack/react-router';
import { useTranslation } from 'react-i18next';
import { planningService } from '@services/planning';
import { useToast } from '@/app/contexts/use-toast';
import { PLANNING_QUERY_KEYS } from './query-keys';
import type { UnseenPlanResponse } from '../types';

export function usePlanNotifications(workspaceId: string | undefined) {
  const { showToast } = useToast();
  const { t } = useTranslation('planning');
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data } = useQuery<UnseenPlanResponse>({
    queryKey: PLANNING_QUERY_KEYS.unseen(workspaceId!),
    queryFn: () => planningService.getUnseenPlan(workspaceId!),
    enabled: !!workspaceId,
    refetchInterval: (query) => (query.state.data?.unseen ? 25000 : false),
  });

  useEffect(() => {
    if (!data?.unseen || !data.plan || !workspaceId) return;

    const planId = data.plan.id;

    showToast({
      variant: 'success',
      message: t('toast.plan_ready'),
      description: t('toast.plan_ready_description'),
    });

    planningService.markSeen(planId).then(() => {
      queryClient.invalidateQueries({ queryKey: PLANNING_QUERY_KEYS.unseen(workspaceId) });
      queryClient.invalidateQueries({ queryKey: PLANNING_QUERY_KEYS.listByWorkspace(workspaceId) });
    });

    navigate({
      to: `/workspaces/${workspaceId}/planning` as never,
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data?.unseen, data?.plan?.id]);
}
