import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import type { BillingCurrentModel } from './model';

type BillingCurrentViewProps = BillingCurrentModel;

const STATUS_COLORS: Record<string, string> = {
  trialing: 'bg-primary/20 text-primary border-primary/30',
  active: 'bg-green-500/20 text-green-400 border-green-500/30',
  past_due: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
  canceled: 'bg-red-500/20 text-red-400 border-red-500/30',
  incomplete: 'bg-surface-container-high/20 text-on-surface-variant border-outline-variant/30',
};

function formatDate(dateStr: string) {
  return new Intl.DateTimeFormat('pt-BR', { day: '2-digit', month: 'long', year: 'numeric' }).format(new Date(dateStr));
}

export function BillingCurrentView({
  subscription,
  isLoading,
  currentPlan,
  trialDaysLeft,
  onManageSubscription,
  onChangePlan,
  portalPending,
}: BillingCurrentViewProps) {
  const { t } = useTranslation('billing');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen bg-surface-container-lowest">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <TopBar hasUnreadNotifications={false} onMenuClick={() => setSidebarOpen(true)} />

      <main className="lg:ml-64 mt-16 p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-4rem)] overflow-y-auto">
        <section className="mb-8" aria-label="Page header">
          <h2 className="text-2xl sm:text-3xl font-headline italic text-on-surface">
            {t('current.title')}
          </h2>
        </section>

        {isLoading ? (
          <div className="flex items-center gap-3 text-sm text-on-surface-variant">
            <div className="h-4 w-4 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
          </div>
        ) : subscription ? (
          <div className="max-w-2xl space-y-4">
            <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-4">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="text-xs text-on-surface-variant uppercase tracking-wider font-bold mb-1">
                    {t('current.planLabel')}
                  </p>
                  <p className="text-xl font-bold text-on-surface">
                    Auropost {subscription.plan_name}
                  </p>
                </div>
                <span className={`text-xs font-bold uppercase tracking-wider px-3 py-1 rounded-full border ${STATUS_COLORS[subscription.status] ?? STATUS_COLORS.incomplete}`}>
                  {t(`current.status.${subscription.status}` as never)}
                </span>
              </div>

              {subscription.status === 'trialing' && trialDaysLeft !== null && (
                <div className="rounded-lg bg-primary/10 border border-primary/20 px-4 py-3 text-sm text-primary">
                  {t('current.trialEndLabel')}{' '}
                  <strong>{t('current.trialDaysLeft', { days: trialDaysLeft })}</strong>
                </div>
              )}

              {subscription.cancel_at_period_end && subscription.cancel_at && (
                <div className="rounded-lg bg-yellow-500/10 border border-yellow-500/20 px-4 py-3 text-sm text-yellow-500">
                  {t('current.cancelScheduled', { date: formatDate(subscription.cancel_at) })}
                </div>
              )}

              <div>
                <p className="text-xs text-on-surface-variant uppercase tracking-wider font-bold mb-1">
                  {subscription.status === 'trialing' ? t('current.trialEndLabel') : t('current.nextBillingLabel')}
                </p>
                <p className="text-sm text-on-surface">
                  {formatDate(subscription.status === 'trialing' && subscription.trial_end
                    ? subscription.trial_end
                    : subscription.current_period_end)}
                </p>
              </div>

              <div className="flex gap-3 pt-2">
                <Button variant="primary" onClick={onChangePlan}>
                  {t('current.changePlan')}
                </Button>
                <Button
                  variant="outline"
                  onClick={onManageSubscription}
                  isLoading={portalPending}
                  disabled={portalPending}
                >
                  {subscription.cancel_at_period_end ? t('current.reactivate') : t('current.manageSubscription')}
                </Button>
              </div>
            </div>

            {currentPlan && (
              <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                <h3 className="text-sm font-semibold text-on-surface mb-4">{t('current.limitsTitle')}</h3>
                <ul className="space-y-2">
                  {currentPlan.limits.posts_per_month > 0 && (
                    <li className="flex items-center gap-2 text-sm text-on-surface">
                      <span className="material-symbols-outlined text-base text-primary">check_circle</span>
                      {t('plans.limits.postsPerMonth', { count: currentPlan.limits.posts_per_month })}
                    </li>
                  )}
                  {currentPlan.limits.emails_per_month > 0 && (
                    <li className="flex items-center gap-2 text-sm text-on-surface">
                      <span className="material-symbols-outlined text-base text-primary">check_circle</span>
                      {t('plans.limits.emailsPerMonth', { count: currentPlan.limits.emails_per_month })}
                    </li>
                  )}
                  {currentPlan.limits.blog_articles_per_month > 0 && (
                    <li className="flex items-center gap-2 text-sm text-on-surface">
                      <span className="material-symbols-outlined text-base text-primary">check_circle</span>
                      {t('plans.limits.blogArticlesPerMonth', { count: currentPlan.limits.blog_articles_per_month })}
                    </li>
                  )}
                  <li className="flex items-center gap-2 text-sm text-on-surface">
                    <span className="material-symbols-outlined text-base text-primary">check_circle</span>
                    {t('plans.limits.maxTeamMembers', { count: currentPlan.limits.max_team_members })}
                  </li>
                  <li className="flex items-center gap-2 text-sm text-on-surface">
                    <span className="material-symbols-outlined text-base text-primary">check_circle</span>
                    {t('plans.limits.competitors', { count: currentPlan.limits.competitors })}
                  </li>
                </ul>
              </div>
            )}
          </div>
        ) : null}
      </main>
    </div>
  );
}
