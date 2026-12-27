import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { Input } from '@components/input';
import { BackButton } from '@components/back-button';
import { TagInput } from '@components/tag-input';
import { AnchorImageUpload } from '@components/anchor-image-upload';
import type { WorkspaceEditPageModel } from './model';

type WorkspaceEditViewProps = WorkspaceEditPageModel;

export function WorkspaceEditView({
  isLoading,
  form,
  onSubmit,
  isPending,
  error,
  onCancelClick,
  INDUSTRY_OPTIONS,
  workspace,
  refetchWorkspace,
}: WorkspaceEditViewProps) {
  const { t } = useTranslation('workspaces');
  const { t: tOnboarding } = useTranslation('onboarding');
  const tOnboardingDyn = tOnboarding as (key: string) => string;
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const {
    register,
    watch,
    setValue,
    formState: { errors },
  } = form;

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
        <section className="mb-6 sm:mb-8" aria-label="Page header">
          <BackButton label={t('edit.backButton')} onClick={onCancelClick} className="mb-4" />
          <h2 className="text-2xl sm:text-3xl font-headline italic text-on-surface">
            {t('edit.title')}
          </h2>
        </section>

        {isLoading ? (
          <div role="status" aria-live="polite" className="flex items-center gap-3 text-sm text-on-surface-variant">
            <div className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
            <span>{t('details.loading')}</span>
          </div>
        ) : (
          <form onSubmit={onSubmit} noValidate className="max-w-2xl space-y-6">
            {error && (
              <div
                role="alert"
                className="rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400"
              >
                {error}
              </div>
            )}

            <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-5">
              <h3 className="text-base font-semibold text-on-surface">{t('edit.sections.general')}</h3>

              <Input
                id="name"
                type="text"
                label={t('edit.fields.name')}
                placeholder={t('edit.fields.namePlaceholder')}
                error={errors.name?.message}
                disabled={isPending}
                {...register('name')}
              />

              <div className="space-y-1.5">
                <label htmlFor="industry" className="block text-sm font-medium text-on-surface">
                  {t('edit.fields.industry')}
                </label>
                <select
                  id="industry"
                  disabled={isPending}
                  className="w-full rounded-lg border border-outline-variant bg-background px-3 py-2 text-sm text-on-surface focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
                  {...register('industry')}
                >
                  <option value="">{t('edit.fields.industryPlaceholder')}</option>
                  {INDUSTRY_OPTIONS.map((option) => (
                    <option key={option} value={option}>
                      {tOnboardingDyn(`step1.industries.${option}`)}
                    </option>
                  ))}
                </select>
                {errors.industry && (
                  <p className="text-xs text-red-400 mt-1">{errors.industry.message}</p>
                )}
              </div>
            </div>

            <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-5">
              <h3 className="text-base font-semibold text-on-surface">{t('edit.sections.onboarding')}</h3>

              {(
                [
                  ['business_description', 'businessDescription'],
                  ['products_services', 'productsServices'],
                  ['competitors', 'competitors'],
                  ['positioning', 'positioning'],
                  ['visual_style', 'visualStyle'],
                  ['visual_identity', 'visualIdentity'],
                ] as [string, string][]
              ).map(([field, labelKey]) => (
                <div key={field} className="space-y-1.5">
                  <label
                    htmlFor={field}
                    className="block text-sm font-medium text-on-surface"
                  >
                    {t(`edit.fields.${labelKey}` as never)}
                  </label>
                  <p className="mt-0 mb-1 text-xs text-on-surface-variant">
                    {t(`edit.fieldDescriptions.${labelKey}` as never)}
                  </p>
                  <textarea
                    id={field}
                    disabled={isPending}
                    placeholder={t(`edit.fields.${labelKey}Placeholder` as never)}
                    rows={3}
                    className="w-full rounded-lg border border-outline-variant bg-background px-3 py-2 text-sm text-on-surface focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary disabled:opacity-50 disabled:cursor-not-allowed resize-none"
                    {...register(field as Parameters<typeof register>[0])}
                  />
                </div>
              ))}

              {(
                [
                  ['voice_tones', 'voiceTones'],
                  ['approved_vocabulary', 'approvedVocabulary'],
                  ['forbidden_terms', 'forbiddenTerms'],
                ] as [keyof typeof form.getValues, string][]
              ).map(([field, labelKey]) => (
                <div key={field as string} className="space-y-1.5">
                  <label className="block text-sm font-medium text-on-surface">
                    {t(`edit.fields.${labelKey}` as never)}
                  </label>
                  <p className="mt-0 mb-1 text-xs text-on-surface-variant">
                    {t(`edit.fieldDescriptions.${labelKey}` as never)}
                  </p>
                  <TagInput
                    value={watch(field as 'voice_tones' | 'approved_vocabulary' | 'forbidden_terms')}
                    onChange={(tags) => setValue(field as 'voice_tones' | 'approved_vocabulary' | 'forbidden_terms', tags)}
                    placeholder={t(`edit.fields.${labelKey}Placeholder` as never)}
                    disabled={isPending}
                  />
                </div>
              ))}
            </div>

            {workspace?.id && (
              <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                <AnchorImageUpload
                  workspaceId={workspace.id}
                  currentImageUrl={workspace.onboarding?.anchor_image_url ?? null}
                  currentDescription={workspace.onboarding?.anchor_description ?? null}
                  anchorStatus={workspace.onboarding?.anchor_status ?? 'pending'}
                  onStatusChange={refetchWorkspace}
                  disabled={isPending}
                />
              </div>
            )}

            <div className="flex gap-3 pb-8">
              <Button
                type="submit"
                variant="primary"
                className="flex-1"
                isLoading={isPending}
                disabled={isPending}
              >
                {isPending ? t('edit.submitting') : t('edit.submit')}
              </Button>
              <Button
                type="button"
                variant="outline"
                onClick={onCancelClick}
                disabled={isPending}
              >
                {t('edit.backButton')}
              </Button>
            </div>
          </form>
        )}
      </main>
    </div>
  );
}
