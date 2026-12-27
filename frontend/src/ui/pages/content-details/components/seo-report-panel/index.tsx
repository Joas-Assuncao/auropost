import { useTranslation } from 'react-i18next';
import type { SeoReport } from '@services/content/types';

const SEVERITY_COLORS: Record<string, string> = {
  critical: 'bg-red-500/15 text-red-400',
  warning: 'bg-amber-500/15 text-amber-400',
  suggestion: 'bg-blue-500/15 text-blue-400',
};

function scoreColor(score: number): string {
  if (score >= 80) return 'text-emerald-400';
  if (score >= 50) return 'text-amber-400';
  return 'text-red-400';
}

export function SeoReportPanel({ seo }: { seo: SeoReport }) {
  const { t } = useTranslation('content');

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-3">
        <span className={`text-2xl font-bold ${scoreColor(seo.score)}`}>{seo.score}</span>
        <span className="text-xs text-on-surface-variant">{t('details.seo.scoreLabel')}</span>
      </div>

      {seo.issues.length > 0 ? (
        <ul className="space-y-2">
          {seo.issues.map((issue, i) => (
            <li key={i} className="flex items-start gap-2 text-sm text-on-surface">
              <span
                className={`shrink-0 text-[0.625rem] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full ${SEVERITY_COLORS[issue.severity] ?? 'bg-surface-container-high text-on-surface'}`}
              >
                {t(`details.seo.severity.${issue.severity}`)}
              </span>
              <span className="text-on-surface-variant">{issue.message}</span>
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-sm text-on-surface-variant">{t('details.seo.noIssues')}</p>
      )}
    </div>
  );
}
