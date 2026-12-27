import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { Spinner } from '@components/spinner';
import { IdeaCard } from './components/idea-card';
import { IdeaFilters } from './components/idea-filters';
import type { IdeaBankModel } from './model';

type IdeaBankViewProps = IdeaBankModel;

export function IdeaBankView({
  ideas,
  isLoading,
  fetchNextPage,
  hasNextPage,
  isFetchingNextPage,
  onOpenCreate,
  onOpenEdit,
  handleStatusChange,
  handleDelete,
  selectedWorkspaceId,
  filters,
  handleFiltersChange,
}: IdeaBankViewProps) {
  const { t } = useTranslation('idea-bank');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen bg-surface-container-lowest">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <TopBar hasUnreadNotifications={false} onMenuClick={() => setSidebarOpen(true)} />

      <main
        className="lg:ml-64 mt-16 p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-4rem)] overflow-y-auto"
        id="main-content"
        role="main"
      >
        {/* Page header */}
        <section className="mb-6 sm:mb-8 flex flex-col sm:flex-row sm:items-end justify-between gap-4" aria-label="Page header">
          <div>
            <h2 className="text-2xl sm:text-3xl lg:text-4xl font-headline italic text-on-surface">
              {t('page.title')}
            </h2>
            <p className="text-on-surface-variant mt-1 sm:mt-2 text-xs sm:text-sm font-medium">
              {t('page.subtitle')}
            </p>
          </div>
          <Button variant="primary" onClick={onOpenCreate} ignoreGlobalBusy>
            {t('page.newIdea')}
          </Button>
        </section>

        {/* Filters */}
        <IdeaFilters
          filters={filters}
          onFiltersChange={handleFiltersChange}
          workspaceId={selectedWorkspaceId ?? ''}
        />

        {/* Content */}
        {isLoading ? (
          <div className="flex items-center justify-center py-24">
            <Spinner size="lg" color="primary" />
          </div>
        ) : ideas.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-24 text-center">
            <span className="material-symbols-outlined text-6xl text-on-surface-variant mb-4" aria-hidden="true">
              lightbulb
            </span>
            <p className="text-on-surface-variant text-sm">
              {filters.status || filters.priority || filters.channel || filters.search
                ? t('page.emptyFiltered')
                : t('page.empty')}
            </p>
            {!filters.status && !filters.priority && !filters.channel && !filters.search && (
              <Button variant="primary" onClick={onOpenCreate} className="mt-6" ignoreGlobalBusy>
                {t('page.newIdea')}
              </Button>
            )}
          </div>
        ) : (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-6">
              {ideas.map((idea) => (
                <IdeaCard
                  key={idea.id}
                  idea={idea}
                  onStatusChange={(status) => handleStatusChange(idea.id, status)}
                  onEdit={() => onOpenEdit(idea)}
                  onDelete={() => handleDelete(idea.id)}
                />
              ))}
            </div>
            {hasNextPage && (
              <div className="mt-6 flex justify-center">
                <Button
                  variant="outline"
                  onClick={() => fetchNextPage()}
                  disabled={isFetchingNextPage}
                  ignoreGlobalBusy
                >
                  {isFetchingNextPage ? t('page.loadingMore') : t('page.loadMore')}
                </Button>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}
