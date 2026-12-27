import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useFormatDate } from '@/lib/use-format-date';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { BackButton } from '@components/back-button';
import { ContentCard } from '@components/content-card';
import { StatusPill } from '@components/status-pill';
import type { WorkspaceContentsPageModel } from './model';

type WorkspaceContentsViewProps = WorkspaceContentsPageModel;

const STATUS_COLORS: Record<string, string> = {
  generating: 'bg-yellow-500/15 text-yellow-400',
  draft: 'bg-blue-500/15 text-blue-400',
  review: 'bg-purple-500/15 text-purple-400',
  approved: 'bg-green-500/15 text-green-400',
  published: 'bg-emerald-500/15 text-emerald-400',
  failed: 'bg-red-500/15 text-red-400',
};

export function WorkspaceContentsView({
  contents,
  isLoading,
  error,
  fetchNextPage,
  hasNextPage,
  isFetchingNextPage,
  onContentClick,
  onGenerateClick,
  onBackClick,
}: WorkspaceContentsViewProps) {
  const { t } = useTranslation('content');
  const formatDate = useFormatDate();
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
          <div className="flex items-center gap-3">
            <BackButton label={t('list.backButton')} onClick={onBackClick} />
          </div>
          <Button variant="primary" onClick={onGenerateClick}>
            {t('list.generateNew')}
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

        {!isLoading && !error && contents.length === 0 && (
          <div className="flex flex-col items-center justify-center py-24 text-center gap-4">
            <span className="material-symbols-outlined text-5xl text-on-surface-variant">article</span>
            <p className="text-on-surface-variant text-sm max-w-xs">{t('list.empty')}</p>
            <Button variant="primary" onClick={onGenerateClick}>
              {t('list.generateNew')}
            </Button>
          </div>
        )}

        {!isLoading && !error && contents.length > 0 && (
          <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {contents.map((content) => (
              <button
                key={content.id}
                onClick={() => onContentClick(content.id)}
                className="text-left hover:border-outline-variant transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary rounded-2xl"
                aria-label={content.title}
              >
                <ContentCard
                  imageUrl={content.thumbnail_url}
                  contentType={content.content_type}
                  medium={content.medium}
                  mediaStatus={content.status}
                  title={content.title}
                  excerpt={content.caption_preview}
                  coverClassName="w-full h-40"
                  coverSize="lg"
                  status={
                    <StatusPill
                      label={t(`list.status.${content.status}`)}
                      colorClass={STATUS_COLORS[content.status] ?? 'bg-surface-container-high text-on-surface'}
                    />
                  }
                  footer={
                    <p className="text-[0.625rem] text-on-surface-variant">
                      {formatDate(new Date(content.created_at))}
                    </p>
                  }
                />
              </button>
            ))}
          </div>
          {hasNextPage && (
            <div className="mt-6 flex justify-center">
              <Button
                variant="outline"
                onClick={() => fetchNextPage()}
                disabled={isFetchingNextPage}
              >
                {isFetchingNextPage ? t('list.loadingMore') : t('list.loadMore')}
              </Button>
            </div>
          )}
          </>
        )}
      </main>
    </div>
  );
}
