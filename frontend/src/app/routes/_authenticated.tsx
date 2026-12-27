import { queryClient } from '@lib/query-client';
import { authService } from '@services/auth';
import { AUTH_QUERY_KEYS } from '@services/auth/hooks/query-keys';
import { tokenStore } from '@services/auth/token-store';
import { SelectedWorkspaceProvider } from '@services/workspace/selected-workspace-provider';
import { TourProvider } from '@services/tour/tour-provider';
import { ToastProvider } from '@app/contexts/toast-provider';
import { PendingContentProvider } from '@app/contexts/pending-content-provider';
import { PendingContentWatcher } from '@app/contexts/pending-content-watcher';
import { PlanNotificationsWatcher } from '@app/contexts/plan-notifications-watcher';
import { OnboardingTour } from '@components/onboarding-tour';
import { TrialLimitModal } from '@components/trial-limit-modal';
import { TrialStartedModal } from '@components/trial-started-modal';
import { createFileRoute, Outlet, redirect } from '@tanstack/react-router';

export const Route = createFileRoute('/_authenticated')({
  beforeLoad: async () => {
    if (!tokenStore.getIdToken()) {
      try {
        await authService.refresh();
      } catch {
        throw redirect({ to: '/login' });
      }
    }

    try {
      await queryClient.fetchQuery({
        queryKey: AUTH_QUERY_KEYS.me,
        queryFn: authService.getMe,
        staleTime: 5 * 60 * 1000,
      });
    } catch {
      throw redirect({ to: '/login' });
    }
  },
  component: () => (
    <ToastProvider>
      <PendingContentProvider>
        <SelectedWorkspaceProvider>
          <TourProvider>
            <PendingContentWatcher />
            <PlanNotificationsWatcher />
            <Outlet />
            <OnboardingTour />
            <TrialLimitModal />
            <TrialStartedModal />
          </TourProvider>
        </SelectedWorkspaceProvider>
      </PendingContentProvider>
    </ToastProvider>
  ),
});
