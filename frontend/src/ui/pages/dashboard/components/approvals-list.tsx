import { useTranslation } from 'react-i18next';
import { Link } from '@tanstack/react-router';
import { Card, Badge, Skeleton } from '@/component-registry';
import type { ScheduleListItem } from '@services/schedule/types';

interface ApprovalsListProps {
  approvals: ScheduleListItem[];
  workspaceId: string | null;
  isLoading: boolean;
}

export function ApprovalsList({ approvals, workspaceId, isLoading }: ApprovalsListProps) {
  const { t } = useTranslation('dashboard');

  return (
    <Card padding="md">
      <h3 className="text-xs font-bold uppercase tracking-widest text-on-surface-variant mb-4">
        {t('pendingApprovals.title')}
      </h3>

      {isLoading ? (
        <div className="space-y-3">
          {[0, 1].map((i) => <Skeleton key={i} height="48px" />)}
        </div>
      ) : approvals.length === 0 ? (
        <p className="text-sm text-on-surface-variant italic">{t('pendingApprovals.empty')}</p>
      ) : (
        <ul className="space-y-3" role="list">
          {approvals.map((approval) => (
            <li key={approval.id}>
              <ApprovalRow approval={approval} workspaceId={workspaceId} />
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}

function ApprovalRow({ approval, workspaceId }: { approval: ScheduleListItem; workspaceId: string | null }) {
  const { t } = useTranslation('dashboard');

  const row = (
    <div className="flex items-center justify-between gap-3 p-2 rounded-lg hover:bg-surface-container-highest transition-colors">
      <div className="min-w-0">
        <p className="text-sm font-bold text-on-surface truncate">{approval.content_title}</p>
        <p className="text-xs text-on-surface-variant italic">{approval.platform}</p>
      </div>
      <Badge variant="warning" size="sm">{t('pendingApprovals.awaiting')}</Badge>
    </div>
  );

  if (!workspaceId) return row;

  return (
    <Link
      to="/workspaces/$workspaceId/schedules/$scheduleId"
      params={{ workspaceId, scheduleId: approval.id }}
    >
      {row}
    </Link>
  );
}
