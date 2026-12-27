import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { BackButton } from '@components/back-button';
import { ComingSoonBadge } from '@components/coming-soon-badge';
import { BrandIcon } from '@components/brand-icon';
import type { SocialPlatform } from '@services/integrations/types';
import type { WorkspaceIntegrationsPageModel } from './model';

type Props = WorkspaceIntegrationsPageModel;

export function WorkspaceIntegrationsView({
  isLoading,
  isDisconnecting,
  connectingPlatform,
  errorMessage,
  successMessage,
  planningBanner,
  platforms,
  accountsByPlatform,
  onConnect,
  onDisconnect,
  onBackClick,
}: Props) {
  const { t } = useTranslation('integrations');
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
            <BackButton label={t('backButton')} onClick={onBackClick} />
          </div>
        </section>

        <div className="max-w-3xl">
          <h2 className="text-2xl sm:text-3xl font-headline italic text-on-surface">
            {t('title')}
          </h2>
          <p className="mt-2 text-sm text-on-surface-variant">{t('subtitle')}</p>

          {planningBanner && (
            <div
              role="status"
              className="mt-4 rounded-lg border border-indigo-700 bg-indigo-950/50 px-4 py-3 text-sm text-indigo-300 flex items-start gap-2"
            >
              <span className="material-symbols-outlined text-base mt-0.5">calendar_month</span>
              {t('banners.planningRequired')}
            </div>
          )}

          {errorMessage && (
            <div
              role="alert"
              className="mt-4 rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400"
            >
              {errorMessage}
            </div>
          )}

          {successMessage && (
            <div
              role="status"
              className="mt-4 rounded-lg border border-emerald-800 bg-emerald-950/50 px-4 py-3 text-sm text-emerald-300"
            >
              {successMessage}
            </div>
          )}

          {isLoading ? (
            <div role="status" aria-live="polite" className="mt-6 flex items-center gap-3 text-sm text-on-surface-variant">
              <div className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
              <span>{t('loading')}</span>
            </div>
          ) : (
            <ul className="mt-6 grid grid-cols-1 sm:grid-cols-2 gap-4" role="list">
              {platforms.map(({ platform, brandColor, comingSoon }) => {
                const account = comingSoon ? undefined : accountsByPlatform.get(platform as SocialPlatform);
                const connected = Boolean(account);
                const isConnecting = connectingPlatform === platform;

                return (
                  <li
                    key={platform}
                    className={`rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-5 flex flex-col gap-4${comingSoon ? ' opacity-60' : ''}`}
                  >
                    <div className="flex items-center gap-3">
                      <div
                        className="h-10 w-10 rounded-lg flex items-center justify-center text-white"
                        style={{ backgroundColor: brandColor }}
                        aria-hidden="true"
                      >
                        <BrandIcon platform={platform} className="h-5 w-5" />
                      </div>
                      <div className="flex-1">
                        <h3 className="text-base font-semibold text-on-surface">
                          {t(`platforms.${platform}`)}
                        </h3>
                        {comingSoon ? null : connected ? (
                          <p className="text-xs text-on-surface-variant">
                            {t('connectedAs', { username: account!.username })}
                          </p>
                        ) : (
                          <p className="text-xs text-on-surface-variant">{t('notConnected')}</p>
                        )}
                      </div>
                    </div>

                    {!comingSoon && connected && account!.reconnect_required && (
                      <div
                        role="status"
                        className="rounded-lg border border-amber-800 bg-amber-950/40 px-3 py-2 text-xs text-amber-300 flex items-start gap-2"
                      >
                        <span className="material-symbols-outlined text-sm mt-0.5">warning</span>
                        <div>
                          <p className="font-semibold">{t('reconnect.badge')}</p>
                          <p>{t('reconnect.reason')}</p>
                        </div>
                      </div>
                    )}

                    {comingSoon ? (
                      <div className="self-start">
                        <ComingSoonBadge />
                      </div>
                    ) : connected && account!.reconnect_required ? (
                      <Button
                        variant="primary"
                        onClick={() => onConnect(platform as SocialPlatform)}
                        disabled={isConnecting}
                      >
                        {isConnecting ? t('actions.connecting') : t('actions.reconnect')}
                      </Button>
                    ) : connected ? (
                      <Button
                        variant="outline"
                        onClick={() => onDisconnect(platform as SocialPlatform)}
                        disabled={isDisconnecting}
                      >
                        {t('actions.disconnect')}
                      </Button>
                    ) : (
                      <Button
                        variant="primary"
                        onClick={() => onConnect(platform as SocialPlatform)}
                        disabled={isConnecting}
                      >
                        {isConnecting ? t('actions.connecting') : t('actions.connect')}
                      </Button>
                    )}
                  </li>
                );
              })}
            </ul>
          )}
        </div>
      </main>
    </div>
  );
}
