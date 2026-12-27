import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { BackButton } from '@components/back-button';
import { ContentRow } from '@components/content-row';
import { StatusPill } from '@components/status-pill';
import type { WorkspaceSchedulesPageModel } from './model';

type WorkspaceSchedulesViewProps = WorkspaceSchedulesPageModel;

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

export function WorkspaceSchedulesView({
  schedules,
  isLoading,
  error,
  onScheduleClick,
  onCreateClick,
  onBackClick,
}: WorkspaceSchedulesViewProps) {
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
          <BackButton label={t('list.backButton')} onClick={onBackClick} />
          <Button variant="primary" onClick={onCreateClick}>
            {t('list.createNew')}
          </Button>
        </section>

        <div className="mb-6">
          <h1 className="text-2xl sm:text-3xl font-headline italic text-on-surface">
            {t('list.title')}
          </h1>
        </div>

        {isLoading && (
          <div role="status" aria-live="polite" className="flex items-center gap-3 text-sm text-on-surface-variant">
            <div className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
            <span>{t('list.loading')}</span>
          </div>
        )}

        {error && !isLoading && (
          <div role="alert" className="rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400">
            {t('errors.generic')}
          </div>
        )}

        {!isLoading && !error && schedules.length === 0 && (
          <div className="flex flex-col items-center justify-center py-24 text-center gap-4">
            <span className="material-symbols-outlined text-5xl text-on-surface-variant">event</span>
            <p className="text-on-surface-variant text-sm max-w-xs">{t('list.empty')}</p>
            <Button variant="primary" onClick={onCreateClick}>
              {t('list.createNew')}
            </Button>
          </div>
        )}

        {!isLoading && !error && schedules.length > 0 && (
          <ul className="space-y-3" aria-label={t('list.title')}>
            {schedules.map((schedule) => (
              <li key={schedule.id}>
                <button
                  onClick={() => onScheduleClick(schedule.id)}
                  className="w-full text-left hover:border-outline-variant transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary rounded-2xl"
                  aria-label={schedule.content_title}
                >
                  <ContentRow
                    imageUrl={schedule.thumbnail_url}
                    contentType={schedule.content_type}
                    medium={schedule.medium}
                    title={schedule.content_title}
                    coverClassName="h-16 w-16 rounded-xl"
                    coverSize="sm"
                    subtitle={
                      <p className="text-xs text-on-surface-variant mt-1">
                        {t(`platforms.${schedule.platform}`, { defaultValue: schedule.platform })} ·{' '}
                        {formatScheduledAt(schedule.scheduled_at)}
                      </p>
                    }
                    status={
                      <StatusPill
                        label={t(`status.${schedule.status}`)}
                        colorClass={STATUS_COLORS[schedule.status] ?? 'bg-surface-container-high text-on-surface'}
                      />
                    }
                  />
                </button>
              </li>
            ))}
          </ul>
        )}
      </main>
    </div>
  );
}
