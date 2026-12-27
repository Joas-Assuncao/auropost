import { useState } from 'react';
import { useFormatDate } from '@/lib/use-format-date';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { PackageCard } from './components/package-card';
import { RecentDrafts } from './components/recent-drafts';
import { NextPostCard } from './components/next-post-card';
import { ApprovalsList } from './components/approvals-list';
import { PlanReadyCard } from './components/plan-ready-card';
import { OnboardingPendingBanner } from './components/onboarding-pending-banner';
import { ReconnectRequiredBanner } from './components/reconnect-required-banner';
import type { DashboardModel } from './model';

type DashboardViewProps = DashboardModel

export function DashboardView({
  companyName,
  quota,
  quotaResetDays,
  quotaLoading,
  recentDrafts,
  contentsLoading,
  pendingApprovals,
  schedulesLoading,
  nextScheduledPost,
  readyPlan,
  plansLoading,
  workspaceId,
  isOnboardingPending,
  hasReconnectRequired,
}: DashboardViewProps) {
  const { t } = useTranslation('dashboard');
  const formatDate = useFormatDate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen bg-surface-container-lowest">
      <Sidebar
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />
      <TopBar
        hasUnreadNotifications
        onMenuClick={() => setSidebarOpen(true)}
      />

      <main
        className="lg:ml-64 mt-16 p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-4rem)] overflow-y-auto"
        id="main-content"
        role="main"
      >
        {/* ── Header ───────────────────────────────────────────────── */}
        <section className="mb-6 sm:mb-10 flex justify-between items-end" aria-label="Page header">
          <div>
            <h2 className="text-2xl sm:text-3xl lg:text-4xl font-headline italic text-on-surface">
              {t('welcome')}{' '}
              <span className="text-primary">{companyName}</span>
            </h2>
            <p className="text-on-surface-variant mt-1 sm:mt-2 text-xs sm:text-sm font-medium">
              {formatDate(new Date(), {
                weekday: 'long',
                year: 'numeric',
                month: 'long',
                day: 'numeric',
              })}
            </p>
          </div>
        </section>

        {isOnboardingPending && (
          <section className="mb-6 sm:mb-10">
            <OnboardingPendingBanner />
          </section>
        )}

        {!isOnboardingPending && hasReconnectRequired && workspaceId && (
          <section className="mb-6 sm:mb-10">
            <ReconnectRequiredBanner workspaceId={workspaceId} />
          </section>
        )}

        <div className="grid grid-cols-12 gap-4 sm:gap-6 lg:gap-8">
          {/* ── Left column ─────────────────────────────────────────── */}
          <div className="col-span-12 lg:col-span-8 space-y-6 sm:space-y-8 lg:space-y-10">
            <NextPostCard
              post={nextScheduledPost}
              workspaceId={workspaceId}
              isLoading={schedulesLoading}
            />

            <RecentDrafts
              drafts={recentDrafts}
              workspaceId={workspaceId}
              isLoading={contentsLoading}
            />
          </div>

          {/* ── Right column ────────────────────────────────────────── */}
          <div className="col-span-12 lg:col-span-4 space-y-4 sm:space-y-6 lg:space-y-8">
            <PackageCard
              used={quota?.used ?? 0}
              total={quota?.quota ?? 0}
              resetDays={quotaLoading ? null : quotaResetDays}
            />
            <ApprovalsList
              approvals={pendingApprovals}
              workspaceId={workspaceId}
              isLoading={schedulesLoading}
            />
            <PlanReadyCard
              plan={readyPlan}
              workspaceId={workspaceId}
              isLoading={plansLoading}
            />
          </div>
        </div>
      </main>
    </div>
  );
}
