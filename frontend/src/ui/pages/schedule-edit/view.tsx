import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import type { ScheduleEditPageModel } from './model';

type ScheduleEditViewProps = ScheduleEditPageModel;

export function ScheduleEditView({
  form,
  onSubmit,
  isLoading,
  isPending,
  submitError,
  onCancelClick,
  platforms,
}: ScheduleEditViewProps) {
  const { t } = useTranslation('schedule');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const {
    register,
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
            {submitError && (
              <div
                role="alert"
                className="rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400"
              >
                {submitError}
              </div>
            )}

            <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-5">
              <div className="space-y-1.5">
                <label htmlFor="platform" className="block text-sm font-medium text-on-surface">
                  {t('create.fields.platform')}
                </label>
                <select
                  id="platform"
                  disabled={isPending}
                  className="w-full rounded-lg border border-outline-variant bg-background px-3 py-2 text-sm text-on-surface focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary cursor-pointer disabled:opacity-50"
                  {...register('platform')}
                >
                  {platforms.map((p) => (
                    <option key={p} value={p}>
                      {t(`platforms.${p}`)}
                    </option>
                  ))}
                </select>
                {errors.platform && (
                  <p className="text-xs text-red-400 mt-1">{errors.platform.message}</p>
                )}
              </div>

              <div className="space-y-1.5">
                <label htmlFor="scheduled_at" className="block text-sm font-medium text-on-surface">
                  {t('create.fields.scheduledAt')}
                </label>
                <input
                  id="scheduled_at"
                  type="datetime-local"
                  disabled={isPending}
                  className="w-full rounded-lg border border-outline-variant bg-background px-3 py-2 text-sm text-on-surface focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary disabled:opacity-50"
                  {...register('scheduled_at')}
                />
                {errors.scheduled_at && (
                  <p className="text-xs text-red-400 mt-1">{errors.scheduled_at.message}</p>
                )}
              </div>
            </div>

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
              <Button type="button" variant="outline" onClick={onCancelClick} disabled={isPending}>
                {t('create.cancel')}
              </Button>
            </div>
          </form>
        )}
      </main>
    </div>
  );
}
