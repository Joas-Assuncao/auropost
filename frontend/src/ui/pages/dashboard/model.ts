import { useEffect, useMemo } from 'react';
import { useNavigate } from '@tanstack/react-router';
import { useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { useAuth } from '@services/auth/hooks/use-auth';
import { useToast } from '@app/contexts/use-toast';
import { BILLING_QUERY_KEYS } from '@services/billing/hooks/query-keys';
import { useQuota } from '@services/billing/hooks/use-quota';
import { integrationsService } from '@services/integrations';
import { useConnectedAccounts } from '@services/integrations/hooks/use-connected-accounts';
import { useSelectedWorkspace } from '@services/workspace/hooks/use-selected-workspace';
import { useOnboardingStatus } from '@services/onboarding/hooks/use-onboarding-status';
import { useListContents } from '@services/content/hooks/use-list-contents';
import { useListSchedules } from '@services/schedule/hooks/use-list-schedules';
import { useListPlans } from '@services/planning/hooks/use-list-plans';
import type { ContentListItem } from '@services/content/types';
import type { ScheduleListItem } from '@services/schedule/types';
import type { EditorialPlan } from '@services/planning/types';
import type { Quota } from '@services/billing/types';

const PUBLISHABLE_PLATFORMS = new Set(['instagram', 'linkedin']);
const RECENT_DRAFTS_LIMIT = 4;
const PENDING_APPROVALS_LIMIT = 4;

export function useDashboardModel() {
  const { user } = useAuth();
  const { showToast } = useToast();
  const { t } = useTranslation('billing');
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  const { selectedWorkspaceId } = useSelectedWorkspace();

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const billing = params.get('billing');
    if (billing === 'success') {
      queryClient.invalidateQueries({ queryKey: BILLING_QUERY_KEYS.subscription });
      window.history.replaceState({}, '', '/dashboard');

      if (selectedWorkspaceId) {
        integrationsService.list(selectedWorkspaceId).then((accounts) => {
          const hasPublishable = accounts.some((a) => PUBLISHABLE_PLATFORMS.has(a.platform));
          if (!hasPublishable) {
            navigate({
              to: '/workspaces/$workspaceId/integrations',
              params: { workspaceId: selectedWorkspaceId },
              search: { reason: 'planning' } as never,
            });
          } else {
            showToast({ variant: 'success', message: t('toast.success'), description: t('toast.successDescription') });
          }
        }).catch(() => {
          showToast({ variant: 'success', message: t('toast.success'), description: t('toast.successDescription') });
        });
      } else {
        showToast({ variant: 'success', message: t('toast.success'), description: t('toast.successDescription') });
      }
    } else if (billing === 'canceled') {
      showToast({ variant: 'info', message: t('toast.canceled') });
      window.history.replaceState({}, '', '/dashboard');
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const companyName = user?.email?.split('@')[0] ?? 'CloudStream Tech';
  const capitalizedCompany = companyName.charAt(0).toUpperCase() + companyName.slice(1);

  const { contents, isLoading: contentsLoading } = useListContents(selectedWorkspaceId ?? undefined);
  const { schedules, isLoading: schedulesLoading } = useListSchedules(selectedWorkspaceId ?? undefined);
  const { data: plansData, isLoading: plansLoading } = useListPlans(selectedWorkspaceId ?? undefined);
  const { quota, isLoading: quotaLoading } = useQuota();
  const { status: onboardingStatus } = useOnboardingStatus();
  const { accounts } = useConnectedAccounts(selectedWorkspaceId ?? '');

  const recentDrafts = useMemo<ContentListItem[]>(
    () =>
      contents
        .filter((c) => c.status === 'draft')
        .sort((a, b) => b.created_at.localeCompare(a.created_at))
        .slice(0, RECENT_DRAFTS_LIMIT),
    [contents],
  );

  const pendingApprovals = useMemo<ScheduleListItem[]>(
    () =>
      schedules
        .filter((s) => s.status === 'pending_approval')
        .slice(0, PENDING_APPROVALS_LIMIT),
    [schedules],
  );

  const nextScheduledPost = useMemo<ScheduleListItem | null>(() => {
    const now = Date.now();
    const upcoming = schedules
      .filter((s) => s.status === 'scheduled' && s.scheduled_at && new Date(s.scheduled_at).getTime() >= now)
      .sort((a, b) => new Date(a.scheduled_at!).getTime() - new Date(b.scheduled_at!).getTime());
    return upcoming[0] ?? null;
  }, [schedules]);

  const readyPlan = useMemo<EditorialPlan | null>(
    () => plansData?.plans.find((p) => p.status === 'ready') ?? null,
    [plansData],
  );

  const quotaResetDays = useMemo(() => {
    if (!quota) return null;
    const msPerDay = 24 * 60 * 60 * 1000;
    const diff = new Date(quota.period_end).getTime() - Date.now();
    return Math.max(0, Math.ceil(diff / msPerDay));
  }, [quota]);

  return {
    companyName: capitalizedCompany,
    quota: quota as Quota | null,
    quotaResetDays,
    quotaLoading,
    recentDrafts,
    contentsLoading,
    pendingApprovals,
    schedulesLoading,
    nextScheduledPost,
    readyPlan,
    plansLoading,
    workspaceId: selectedWorkspaceId,
    isOnboardingPending: onboardingStatus?.onboarding_completed === false,
    hasReconnectRequired: accounts.some((a) => a.reconnect_required),
  };
}

export type DashboardModel = ReturnType<typeof useDashboardModel>;
