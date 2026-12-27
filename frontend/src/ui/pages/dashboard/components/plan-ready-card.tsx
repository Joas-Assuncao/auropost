import { useTranslation } from 'react-i18next';
import { Link } from '@tanstack/react-router';
import { Card, Badge, Skeleton } from '@/component-registry';
import type { EditorialPlan } from '@services/planning/types';

interface PlanReadyCardProps {
  plan: EditorialPlan | null;
  workspaceId: string | null;
  isLoading: boolean;
}

export function PlanReadyCard({ plan, workspaceId, isLoading }: PlanReadyCardProps) {
  const { t } = useTranslation('dashboard');

  return (
    <Card padding="md">
      <h3 className="text-xs font-bold uppercase tracking-widest text-on-surface-variant mb-4">
        {t('planReady.title')}
      </h3>

      {isLoading ? (
        <Skeleton height="64px" />
      ) : !plan ? (
        <p className="text-sm text-on-surface-variant italic">{t('planReady.empty')}</p>
      ) : (
        <PlanContent plan={plan} workspaceId={workspaceId} />
      )}
    </Card>
  );
}

function PlanContent({ plan, workspaceId }: { plan: EditorialPlan; workspaceId: string | null }) {
  const { t } = useTranslation('dashboard');

  const content = (
    <div className="flex items-center justify-between gap-3 p-2 rounded-lg hover:bg-surface-container-highest transition-colors">
      <div className="min-w-0">
        <p className="text-sm font-bold text-on-surface truncate">
          {plan.title ?? t('planReady.untitled')}
        </p>
        <p className="text-xs text-on-surface-variant italic">
          {t('planReady.itemCount', { count: plan.planned_count })}
        </p>
      </div>
      <Badge variant="info" size="sm">{t('planReady.ready')}</Badge>
    </div>
  );

  if (!workspaceId) return content;

  return (
    <Link to="/workspaces/$workspaceId/planning" params={{ workspaceId }}>
      {content}
    </Link>
  );
}
