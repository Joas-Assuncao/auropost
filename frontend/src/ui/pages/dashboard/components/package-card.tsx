import { useTranslation } from 'react-i18next';
import { Card } from '@/component-registry';

interface PackageCardProps {
  used: number;
  total: number;
  resetDays: number | null;
}

export function PackageCard({ used, total, resetDays }: PackageCardProps) {
  const { t } = useTranslation('dashboard');
  const percent = total > 0 ? Math.round((used / total) * 100) : 0;

  return (
    <Card
      className="relative overflow-hidden group"
      aria-label={t('packageCard.title')}
    >

      <h3 className="text-xs font-bold uppercase tracking-widest text-on-surface-variant mb-6">
        {t('packageCard.title')}
      </h3>

      <div className="flex justify-between items-end mb-4">
        <div className="text-4xl font-headline italic">
          {used}
          <span className="text-xl text-on-surface-variant ml-1 italic">
            / {total} {t('packageCard.posts')}
          </span>
        </div>
        <span className="text-xs text-primary font-bold">
          {percent}% {t('packageCard.used')}
        </span>
      </div>

      <div
        className="h-2 w-full bg-surface-container-highest rounded-full overflow-hidden"
        role="progressbar"
        aria-valuenow={used}
        aria-valuemin={0}
        aria-valuemax={total}
        aria-label={t('packageCard.title')}
      >
        <div
          className="h-full bg-primary transition-all duration-700"
          style={{ width: `${percent}%` }}
        />
      </div>

      {resetDays !== null && (
        <p className="mt-4 text-xs text-on-surface-variant italic">
          {t('packageCard.resetIn', { days: resetDays })}
        </p>
      )}
    </Card>
  );
}
