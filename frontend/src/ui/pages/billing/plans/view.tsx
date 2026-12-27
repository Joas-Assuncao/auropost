import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { BillingPeriodToggle } from '@components/billing-period-toggle';
import type { BillingPlansModel } from './model';

type BillingPlansViewProps = BillingPlansModel;

function formatPrice(value: number) {
  return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', minimumFractionDigits: 0 }).format(value);
}

export function BillingPlansView({
  period,
  setPeriod,
  plans,
  isLoading,
  subscription,
  isCurrentPlan,
  getPlanPrice,
  onSelectPlan,
  loadingPlanId,
}: BillingPlansViewProps) {
  const { t } = useTranslation('billing');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen bg-surface-container-lowest">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <TopBar hasUnreadNotifications={false} onMenuClick={() => setSidebarOpen(true)} />

      <main className="lg:ml-64 mt-16 p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-4rem)] overflow-y-auto">
        <section className="mb-8 text-center" aria-label="Page header">
          <h2 className="text-3xl sm:text-4xl font-headline italic text-on-surface mb-2">
            {t('plans.title')}
          </h2>
          <p className="text-on-surface-variant text-sm mb-6">{t('plans.subtitle')}</p>
          <div className="flex justify-center">
            <BillingPeriodToggle value={period} onChange={setPeriod} />
          </div>
        </section>

        {isLoading ? (
          <div className="flex items-center justify-center gap-3 text-sm text-on-surface-variant py-20">
            <div className="h-5 w-5 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto">
            {plans.map((plan) => {
              const isRecommended = plan.name === 'Growth';
              const isCurrent = isCurrentPlan(plan);
              const isLoadingThis = loadingPlanId === plan.id;
              const price = getPlanPrice(plan);

              return (
                <div
                  key={plan.id}
                  className={`relative rounded-2xl border p-6 flex flex-col gap-5 transition-all ${
                    isCurrent
                      ? 'border-green-500 bg-green-500/5'
                      : isRecommended
                        ? 'border-primary bg-primary/5'
                        : 'border-outline-variant bg-surface-container-low/60 backdrop-blur-xl'
                  }`}
                >
                  {isCurrent && (
                    <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                      <span className="bg-green-500 text-white text-[0.625rem] font-bold uppercase tracking-wider px-3 py-1 rounded-full">
                        {t('plans.yourPlan')}
                      </span>
                    </div>
                  )}
                  {!isCurrent && isRecommended && (
                    <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                      <span className="bg-primary text-white text-[0.625rem] font-bold uppercase tracking-wider px-3 py-1 rounded-full">
                        {t('plans.recommended')}
                      </span>
                    </div>
                  )}

                  <div>
                    <h3 className="text-lg font-bold text-on-surface mb-1">{plan.name}</h3>
                    <div className="flex items-baseline gap-1">
                      <span className="text-3xl font-bold text-on-surface">{formatPrice(price)}</span>
                      <span className="text-on-surface-variant text-sm">
                        {period === 'monthly' ? t('plans.perMonth') : t('plans.perYear')}
                      </span>
                    </div>
                  </div>

                  <ul className="space-y-2 flex-1">
                    {plan.limits.posts_per_month > 0 && (
                      <li className="flex items-center gap-2 text-sm text-on-surface">
                        <span className="material-symbols-outlined text-base text-primary">check_circle</span>
                        {t('plans.limits.postsPerMonth', { count: plan.limits.posts_per_month })}
                      </li>
                    )}
                    {plan.limits.emails_per_month > 0 && (
                      <li className="flex items-center gap-2 text-sm text-on-surface">
                        <span className="material-symbols-outlined text-base text-primary">check_circle</span>
                        {t('plans.limits.emailsPerMonth', { count: plan.limits.emails_per_month })}
                      </li>
                    )}
                    {plan.limits.blog_articles_per_month > 0 && (
                      <li className="flex items-center gap-2 text-sm text-on-surface">
                        <span className="material-symbols-outlined text-base text-primary">check_circle</span>
                        {t('plans.limits.blogArticlesPerMonth', { count: plan.limits.blog_articles_per_month })}
                      </li>
                    )}
                    <li className="flex items-center gap-2 text-sm text-on-surface">
                      <span className="material-symbols-outlined text-base text-primary">check_circle</span>
                      {t('plans.limits.maxTeamMembers', { count: plan.limits.max_team_members })}
                    </li>
                    <li className="flex items-center gap-2 text-sm text-on-surface">
                      <span className="material-symbols-outlined text-base text-primary">check_circle</span>
                      {t('plans.limits.competitors', { count: plan.limits.competitors })}
                    </li>
                  </ul>

                  <Button
                    variant={isRecommended ? 'primary' : 'outline'}
                    className="w-full"
                    disabled={isCurrent || isLoadingThis}
                    isLoading={isLoadingThis}
                    onClick={() => onSelectPlan(plan)}
                  >
                    {isCurrent
                      ? t('plans.currentPlan')
                      : subscription
                        ? t('plans.switchToThisPlan')
                        : t('plans.startTrial')}
                  </Button>
                </div>
              );
            })}
          </div>
        )}
      </main>
    </div>
  );
}
