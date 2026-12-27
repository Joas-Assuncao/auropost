import { useTranslation } from 'react-i18next';
import { cn } from '@lib/cn';

interface BillingPeriodToggleProps {
  value: 'monthly' | 'yearly';
  onChange: (value: 'monthly' | 'yearly') => void;
}

export function BillingPeriodToggle({ value, onChange }: BillingPeriodToggleProps) {
  const { t } = useTranslation('billing');

  return (
    <div className="inline-flex items-center gap-1 rounded-full border border-outline-variant bg-surface-container-low/60 p-1">
      <button
        type="button"
        onClick={() => onChange('monthly')}
        className={cn(
          'rounded-full px-4 py-1.5 text-sm font-medium transition-all duration-200',
          value === 'monthly'
            ? 'bg-primary text-white'
            : 'text-on-surface-variant hover:text-on-surface',
        )}
      >
        {t('plans.periodMonthly')}
      </button>
      <button
        type="button"
        onClick={() => onChange('yearly')}
        className={cn(
          'rounded-full px-4 py-1.5 text-sm font-medium transition-all duration-200 flex items-center gap-2',
          value === 'yearly'
            ? 'bg-primary text-white'
            : 'text-on-surface-variant hover:text-on-surface',
        )}
      >
        {t('plans.periodYearly')}
        <span className={cn(
          'text-[0.625rem] font-bold uppercase tracking-wider rounded-full px-1.5 py-0.5',
          value === 'yearly' ? 'bg-white/20 text-white' : 'bg-primary/20 text-primary',
        )}>
          {t('plans.yearlyDiscount')}
        </span>
      </button>
    </div>
  );
}
