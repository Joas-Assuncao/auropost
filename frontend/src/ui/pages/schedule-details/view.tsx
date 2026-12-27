import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { BackButton } from '@components/back-button';
import { ContentCover } from '@components/content-cover';
import { ApprovalSection } from './approval-section';
import type { ScheduleDetailsPageModel } from './model';

type ScheduleDetailsViewProps = ScheduleDetailsPageModel;

const STATUS_COLORS: Record<string, string> = {
  pending_approval: 'bg-amber-500/15 text-amber-400',
  scheduled: 'bg-sky-500/15 text-sky-400',
  publishing: 'bg-yellow-500/15 text-yellow-400',
  published: 'bg-emerald-500/15 text-emerald-400',
  failed: 'bg-red-500/15 text-red-400',
  canceled: 'bg-surface-container-high/15 text-on-surface-variant',
};

function formatScheduledAt(value: string | null): string {
  if (!value) return '—';
  return new Date(value).toLocaleString();
}

export function ScheduleDetailsView({
  schedule,
  isLoading,
  canApproveOrReject,
  canEdit,
  canCancel,
  canReactivate,
  isActing,
  onApprove,
  onReject,
  onEditClick,
  onCancel,
  onReactivate,
  onBackClick,
  scheduleId,
}: ScheduleDetailsViewProps & { scheduleId: string }) {
  const { t } = useTranslation('schedule');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen bg-surface-container-lowest">
      <Sidebar
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />
      <TopBar hasUnreadNotifications={false} onMenuClick={() => setSidebarOpen(true)} />

      <main
        className="lg:ml-64 mt-16 p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-4rem)] overflow-y-auto"
        id="main-content"
        role="main"
      >
        <section className="mb-6 sm:mb-8 flex items-center justify-between gap-4" aria-label="Page header">
          <BackButton label={t('details.backButton')} onClick={onBackClick} />
        </section>

        {isLoading && (
          <div role="status" aria-live="polite" className="flex items-center gap-3 text-sm text-on-surface-variant">
            <div className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
            <span>{t('details.loading')}</span>
          </div>
        )}

        {schedule && !isLoading && (
          <div className="max-w-3xl space-y-6">
            <div className="flex items-start gap-3">
              <div className="flex-1">
                <h1 className="text-2xl sm:text-3xl font-headline italic text-on-surface">
                  {schedule.content_title}
                </h1>
                <div className="flex items-center gap-3 mt-2">
                  <span
                    className={`text-[0.625rem] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full ${STATUS_COLORS[schedule.status] ?? 'bg-surface-container-high text-on-surface'}`}
                  >
                    {t(`status.${schedule.status}`)}
                  </span>
                  <span className="text-xs text-on-surface-variant">
                    {t(`platforms.${schedule.platform}`, { defaultValue: schedule.platform })}
                  </span>
                </div>
              </div>
            </div>

            <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-3">
              <h2 className="text-base font-semibold text-on-surface">
                {t('details.scheduling')}
              </h2>
              <p className="text-sm text-on-surface">
                <span className="text-on-surface-variant">{t('details.scheduledAt')}: </span>
                {formatScheduledAt(schedule.scheduled_at)}
              </p>
              {schedule.published_at && (
                <p className="text-sm text-on-surface">
                  <span className="text-on-surface-variant">{t('details.publishedAt')}: </span>
                  {formatScheduledAt(schedule.published_at)}
                </p>
              )}
            </div>

            <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
              <h2 className="text-base font-semibold text-on-surface mb-4">
                {t('details.preview')}
              </h2>
              <ContentCover
                imageUrl={schedule.thumbnail_url}
                contentType={schedule.content_type}
                medium={schedule.medium}
                title={schedule.content_title}
                excerpt={schedule.content_caption}
                size="lg"
                fit="contain"
                className="w-full max-w-md aspect-4/3 rounded-xl"
              />
            </div>

            {schedule.content_caption && (
              <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                <h2 className="text-base font-semibold text-on-surface mb-3">
                  {t('details.caption')}
                </h2>
                <p className="text-sm text-on-surface whitespace-pre-wrap leading-relaxed">
                  {schedule.content_caption}
                </p>
              </div>
            )}

            <ApprovalSection scheduleId={scheduleId} status={schedule.status} />

            <div className="flex flex-wrap gap-3 pb-8">
              {canApproveOrReject && (
                <>
                  <Button variant="primary" onClick={onApprove} disabled={isActing}>
                    {t('details.approve')}
                  </Button>
                  <Button variant="outline" onClick={onReject} disabled={isActing}>
                    {t('details.reject')}
                  </Button>
                </>
              )}
              {canEdit && (
                <Button variant="outline" onClick={onEditClick} disabled={isActing}>
                  {t('details.edit')}
                </Button>
              )}
              {canCancel && !canApproveOrReject && (
                <Button variant="outline" onClick={onCancel} disabled={isActing}>
                  {t('details.cancel')}
                </Button>
              )}
              {canReactivate && (
                <Button variant="outline" onClick={onReactivate} disabled={isActing}>
                  {t('details.reactivate')}
                </Button>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
