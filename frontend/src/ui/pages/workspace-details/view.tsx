import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { BackButton } from '@components/back-button';
import { LogoUpload } from '@components/logo-upload';
import type { WorkspaceDetailsPageModel } from './model';

type WorkspaceDetailsViewProps = WorkspaceDetailsPageModel;

export function WorkspaceDetailsView({
  workspace,
  isLoading,
  error,
  refetchWorkspace,
  onEditClick,
  onBackClick,
  onGenerateContentClick,
}: WorkspaceDetailsViewProps) {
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
        <section className="mb-6 sm:mb-8 flex items-center justify-between gap-4" aria-label="Page header">
          <div className="flex items-center gap-3">
            <BackButton label={t('details.backButton')} onClick={onBackClick} />
          </div>
          {workspace && (
            <div className="flex items-center gap-3">
              <Button variant="outline" onClick={onEditClick}>
                {t('details.editButton')}
              </Button>
              <Button variant="primary" onClick={onGenerateContentClick}>
                {t('details.generateContentButton')}
              </Button>
            </div>
          )}
        </section>

        {isLoading && (
          <div role="status" aria-live="polite" className="flex items-center gap-3 text-sm text-on-surface-variant">
            <div className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
            <span>{t('details.loading')}</span>
          </div>
        )}

        {error && !isLoading && (
          <div role="alert" className="rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400">
            {t('details.notFound')}
          </div>
        )}

        {workspace && !isLoading && (
          <div className="max-w-3xl space-y-6">
            <div className="flex items-start gap-4">
              {workspace.onboarding && (
                <LogoUpload
                  workspaceId={workspace.id}
                  currentLogoUrl={workspace.onboarding.logo_url}
                  logoStatus={workspace.onboarding.logo_status}
                  onStatusChange={refetchWorkspace}
                />
              )}
              <div>
                <h2 className="text-2xl sm:text-3xl font-headline italic text-on-surface">
                  {workspace.name}
                </h2>
                <span className="inline-block mt-2 text-xs font-medium text-primary bg-primary/10 rounded-full px-2.5 py-0.5">
                  {tOnboarding(`step1.industries.${workspace.industry}`, { defaultValue: workspace.industry })}
                </span>
              </div>
            </div>

            <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
              <h3 className="text-base font-semibold text-on-surface mb-4">
                {t('details.sections.general')}
              </h3>
              <dl className="space-y-3">
                <div>
                  <dt className="text-xs font-medium text-on-surface-variant uppercase tracking-wider">
                    {t('details.fields.name')}
                  </dt>
                  <dd className="mt-1 text-sm text-on-surface">{workspace.name}</dd>
                </div>
                <div>
                  <dt className="text-xs font-medium text-on-surface-variant uppercase tracking-wider">
                    {t('details.fields.industry')}
                  </dt>
                  <dd className="mt-1 text-sm text-on-surface">{tOnboarding(`step1.industries.${workspace.industry}`, { defaultValue: workspace.industry })}</dd>
                </div>
              </dl>
            </div>

            <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
              <h3 className="text-base font-semibold text-on-surface mb-4">
                {t('details.sections.onboarding')}
              </h3>
              {workspace.onboarding ? (
                <dl className="space-y-4">
                  {(
                    [
                      ['businessDescription', workspace.onboarding.business_description],
                      ['productsServices', workspace.onboarding.products_services],
                      ['competitors', workspace.onboarding.competitors],
                      ['positioning', workspace.onboarding.positioning ?? ''],
                      ['visualStyle', workspace.onboarding.visual_style ?? ''],
                      ['visualIdentity', workspace.onboarding.visual_identity],
                    ] as [string, string][]
                  ).map(([key, value]) => (
                    <div key={key}>
                      <dt className="text-xs font-medium text-on-surface-variant uppercase tracking-wider">
                        {t(`details.fields.${key}` as never)}
                      </dt>
                      <dd className="mt-1 text-sm text-on-surface whitespace-pre-wrap">
                        {value || '—'}
                      </dd>
                    </div>
                  ))}

                  {workspace.onboarding.voice_tones && workspace.onboarding.voice_tones.length > 0 && (
                    <div>
                      <dt className="text-xs font-medium text-on-surface-variant uppercase tracking-wider">
                        {t('details.fields.voiceTones')}
                      </dt>
                      <dd className="mt-1 flex flex-wrap gap-1.5">
                        {workspace.onboarding.voice_tones.map((tone) => (
                          <span
                            key={tone}
                            className="text-xs font-medium text-primary bg-primary/10 rounded-full px-2.5 py-0.5"
                          >
                            {tone}
                          </span>
                        ))}
                      </dd>
                    </div>
                  )}
                </dl>
              ) : (
                <p className="text-sm text-on-surface-variant">{t('details.noOnboarding')}</p>
              )}
            </div>

            {workspace.onboarding && workspace.onboarding.personas.length > 0 && (
              <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                <h3 className="text-base font-semibold text-on-surface mb-4">
                  {t('details.sections.personas')}
                </h3>
                <div className="space-y-4">
                  {workspace.onboarding.personas.map((persona) => (
                    <div key={persona.id} className="rounded-xl border border-outline-variant bg-background/60 p-4 space-y-2">
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-sm font-medium text-on-surface">{persona.name}</span>
                        {persona.age_range && (
                          <span className="text-xs text-on-surface-variant">{persona.age_range}</span>
                        )}
                      </div>
                      {persona.description && (
                        <p className="text-xs text-on-surface-variant">{persona.description}</p>
                      )}
                      {persona.pain_points && persona.pain_points.length > 0 && (
                        <div className="flex flex-wrap gap-1">
                          {persona.pain_points.map((point) => (
                            <span key={point} className="text-xs text-on-surface-variant bg-surface-container-high rounded px-2 py-0.5">
                              {point}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
