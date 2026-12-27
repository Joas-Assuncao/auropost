import { useTranslation } from 'react-i18next';
import { Link } from '@tanstack/react-router';
import { Card, Skeleton } from '@/component-registry';
import { ContentRow } from '@components/content-row';
import { useFormatDate } from '@/lib/use-format-date';
import type { ScheduleListItem } from '@services/schedule/types';

interface NextPostCardProps {
  post: ScheduleListItem | null;
  workspaceId: string | null;
  isLoading: boolean;
}

export function NextPostCard({ post, workspaceId, isLoading }: NextPostCardProps) {
  const { t } = useTranslation('dashboard');
  const formatDate = useFormatDate();

  return (
    <section aria-labelledby="next-post-title">
      <h3
        id="next-post-title"
        className="text-xl sm:text-2xl font-headline italic text-on-surface mb-4 sm:mb-6"
      >
        {t('nextPost.title')}
      </h3>

      {isLoading ? (
        <Skeleton shape="rect" height="140px" />
      ) : !post ? (
        <Card padding="md">
          <p className="text-sm text-on-surface-variant italic">{t('nextPost.empty')}</p>
        </Card>
      ) : (
        <PostCardContent post={post} workspaceId={workspaceId} formatDate={formatDate} t={t} />
      )}
    </section>
  );
}

function PostCardContent({
  post,
  workspaceId,
  formatDate,
  t,
}: {
  post: ScheduleListItem;
  workspaceId: string | null;
  formatDate: ReturnType<typeof useFormatDate>;
  t: (key: 'nextPost.openSchedule') => string;
}) {
  const scheduledDate = post.scheduled_at ? new Date(post.scheduled_at) : null;

  const inner = (
    <ContentRow
      imageUrl={post.thumbnail_url}
      contentType={post.content_type}
      medium={post.medium}
      title={post.content_title}
      excerpt={post.caption_preview}
      coverClassName="w-32 h-32"
      coverSize="md"
      subtitle={
        <>
          <p className="text-xs text-primary font-bold uppercase tracking-widest">{post.platform}</p>
          {scheduledDate && (
            <p className="text-xs text-on-surface-variant italic mt-2">
              {formatDate(scheduledDate, { day: '2-digit', month: 'long' })}
              {' · '}
              {scheduledDate.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' })}
            </p>
          )}
        </>
      }
    />
  );

  if (!workspaceId) return inner;

  return (
    <Link
      to="/workspaces/$workspaceId/schedules/$scheduleId"
      params={{ workspaceId, scheduleId: post.id }}
      aria-label={t('nextPost.openSchedule')}
    >
      {inner}
    </Link>
  );
}
