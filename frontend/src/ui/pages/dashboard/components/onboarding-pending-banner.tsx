import { useTranslation } from 'react-i18next';
import { Link } from '@tanstack/react-router';
import { Card } from '@/component-registry';

export function OnboardingPendingBanner() {
  const { t } = useTranslation('dashboard');

  return (
    <Card padding="md" className="border-primary/30 bg-primary/5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <p className="text-sm font-bold text-on-surface">{t('onboardingPending.title')}</p>
          <p className="text-xs text-on-surface-variant mt-0.5">{t('onboardingPending.description')}</p>
        </div>
        <Link
          to="/onboarding"
          className="shrink-0 inline-flex items-center justify-center rounded-lg bg-primary text-on-primary text-sm font-medium px-4 py-2 hover:opacity-90 transition-opacity"
        >
          {t('onboardingPending.cta')}
        </Link>
      </div>
    </Card>
  );
}
