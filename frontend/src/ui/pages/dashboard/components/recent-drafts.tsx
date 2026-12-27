import { useTranslation } from 'react-i18next';
import { Link } from '@tanstack/react-router';
import { Card, Skeleton, linkVariants } from '@/component-registry';
import { ContentCard } from '@components/content-card';
import type { ContentListItem } from '@services/content/types';

interface RecentDraftsProps {
  drafts: ContentListItem[];
  workspaceId: string | null;
  isLoading: boolean;
}

export function RecentDrafts({ drafts, workspaceId, isLoading }: RecentDraftsProps) {
  const { t } = useTranslation('dashboard');

  return (
    <section aria-labelledby="recent-drafts-title">
      <div className="flex items-center justify-between mb-4 sm:mb-6">
        <h3
          id="recent-drafts-title"
          className="text-xl sm:text-2xl font-headline italic text-on-surface"
        >
          {t('recentDrafts.title')}
        </h3>
        {workspaceId && (
          <Link
            to="/workspaces/$workspaceId/contents"
            params={{ workspaceId }}
            className={`text-xs font-bold ${linkVariants({ variant: 'muted' })}`}
          >
            {t('recentDrafts.viewAll')}
          </Link>
        )}
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
          {[0, 1, 2].map((i) => <Skeleton key={i} shape="rect" height="200px" />)}
        </div>
      ) : drafts.length === 0 ? (
        <Card padding="md">
          <p className="text-sm text-on-surface-variant italic">{t('recentDrafts.empty')}</p>
        </Card>
      ) : (
        <ul className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6" role="list">
          {drafts.map((draft) => (
            <li key={draft.id}>
              <DraftCard draft={draft} workspaceId={workspaceId} />
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

function DraftCard({ draft, workspaceId }: { draft: ContentListItem; workspaceId: string | null }) {
  const { t } = useTranslation('dashboard');

  const card = (
    <ContentCard
      imageUrl={draft.thumbnail_url}
      contentType={draft.content_type}
      medium={draft.medium}
      mediaStatus={draft.status}
      title={draft.title}
      excerpt={draft.caption_preview}
      coverClassName="h-32"
      coverSize="md"
    />
  );

  if (!workspaceId) return <article>{card}</article>;

  return (
    <article>
      <Link
        to="/workspaces/$workspaceId/contents/$contentId"
        params={{ workspaceId, contentId: draft.id }}
        aria-label={t('recentDrafts.openDraft', { title: draft.title })}
      >
        {card}
      </Link>
    </article>
  );
}
