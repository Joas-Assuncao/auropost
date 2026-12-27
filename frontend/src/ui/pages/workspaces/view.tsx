import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import type { WorkspacesPageModel } from './model';

type WorkspacesViewProps = WorkspacesPageModel;

export function WorkspacesView({
  workspaces,
  isLoading,
  isPending,
  error,
  startNewWorkspaceOnboarding,
  onWorkspaceClick,
}: WorkspacesViewProps) {
  const { t } = useTranslation('workspaces');
  const { t: tOnboarding } = useTranslation('onboarding');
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
        <section className="mb-6 sm:mb-10 flex items-start justify-between" aria-label="Page header">
          <div>
            <h2 className="text-2xl sm:text-3xl lg:text-4xl font-headline italic text-on-surface">
              {t('title')}
            </h2>
            <p className="text-on-surface-variant mt-1 sm:mt-2 text-xs sm:text-sm font-medium">
              {t('subtitle')}
            </p>
          </div>
          <Button
            variant="primary"
            onClick={startNewWorkspaceOnboarding}
            isLoading={isPending}
            disabled={isPending}
            aria-label={t('createButton')}
          >
            {t('createButton')}
          </Button>
        </section>

        {error && (
          <div
            role="alert"
            className="mb-6 rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400"
          >
            {error}
          </div>
        )}

        <div className="max-w-4xl">
          {isLoading ? (
            <div
              role="status"
              aria-live="polite"
              className="flex items-center gap-3 text-sm text-on-surface-variant"
            >
              <div className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
              <span>{t('loading')}</span>
            </div>
          ) : workspaces.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-outline-variant bg-surface-container-low/40 p-10 text-center">
              <p className="text-on-surface-variant text-sm">{t('empty')}</p>
              <Button
                variant="outline"
                className="mt-4"
                onClick={startNewWorkspaceOnboarding}
                isLoading={isPending}
                disabled={isPending}
              >
                {t('createButton')}
              </Button>
            </div>
          ) : (
            <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3" role="list">
              {workspaces.map((workspace) => (
                <li key={workspace.id}>
                  <button
                    onClick={() => onWorkspaceClick(workspace.id)}
                    className="w-full text-left rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-5 flex flex-col gap-2 hover:border-outline-variant hover:bg-surface-container/60 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary cursor-pointer"
                  >
                    <h3 className="text-base font-semibold text-on-surface truncate">
                      {workspace.name}
                    </h3>
                    <span className="inline-block text-xs font-medium text-primary bg-primary/10 rounded-full px-2.5 py-0.5 self-start">
                      {tOnboarding(`step1.industries.${workspace.industry}`, { defaultValue: workspace.industry })}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      </main>
    </div>
  );
}
