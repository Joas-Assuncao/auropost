import { useTranslation } from 'react-i18next';
import { Link } from '@tanstack/react-router';
import { Card } from '@/component-registry';

interface ReconnectRequiredBannerProps {
  workspaceId: string;
}

export function ReconnectRequiredBanner({ workspaceId }: ReconnectRequiredBannerProps) {
  const { t } = useTranslation('dashboard');

  return (
    <Card padding="md" className="border-amber-700/40 bg-amber-950/20">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <p className="text-sm font-bold text-on-surface">{t('reconnectRequired.title')}</p>
          <p className="text-xs text-on-surface-variant mt-0.5">{t('reconnectRequired.description')}</p>
        </div>
        <Link
          to="/workspaces/$workspaceId/integrations"
          params={{ workspaceId }}
          className="shrink-0 inline-flex items-center justify-center rounded-lg bg-primary text-on-primary text-sm font-medium px-4 py-2 hover:opacity-90 transition-opacity"
        >
          {t('reconnectRequired.cta')}
        </Link>
      </div>
    </Card>
  );
}
