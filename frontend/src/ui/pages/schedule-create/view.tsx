import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { ImageVariantPreview } from '@components/image-variant-preview';
import { ImageCropModal } from '@components/image-crop-modal';
import { platformNeedsAdaptation } from '@services/content/hooks/use-image-variant';
import type { ScheduleCreatePageModel } from './model';

type ScheduleCreateViewProps = ScheduleCreatePageModel;

export function ScheduleCreateView({
  form,
  onSubmit,
  isPending,
  submitError,
  onCancelClick,
  contentsLoading,
  eligibleContents,
  platforms,
  selectedImage,
  isCarousel,
  carouselImages,
  carouselVariants,
  carouselVariantsLoading,
  variant,
  variantLoading,
  cropTarget,
  cropModalOpen,
  openCropModal,
  openCarouselCrop,
  closeCropModal,
  handleAdjustCrop,
  watchedPlatform,
}: ScheduleCreateViewProps) {
  const { t } = useTranslation('schedule');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const {
    register,
    formState: { errors },
  } = form;

  const showPreview = isCarousel ? carouselImages.length > 0 : !!selectedImage;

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
            {t('create.title')}
          </h2>
          <p className="text-sm text-on-surface-variant mt-1">{t('create.subtitle')}</p>
        </section>

        <div className="max-w-3xl flex flex-col gap-6">
          {showPreview && isCarousel && (
            <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
              <p className="text-sm font-medium text-on-surface mb-4">
                {t('create.imagePreview.title')}
              </p>
              <div
                className="flex gap-3 overflow-x-auto snap-x snap-mandatory pb-2"
                style={{ scrollbarWidth: 'thin', scrollbarColor: '#334155 transparent' }}
              >
                {carouselImages.map((img, idx) => {
                  const adapted = platformNeedsAdaptation(watchedPlatform);
                  const displayUrl = carouselVariants[img.id]?.image_url ?? img.image_url;
                  const isLoadingSlide = carouselVariantsLoading && adapted;
                  return (
                    <div key={img.id} className="snap-start shrink-0 flex flex-col items-center gap-1 w-48">
                      <div
                        className="relative w-full rounded-xl overflow-hidden border border-outline-variant bg-surface-container-low"
                        style={{ aspectRatio: adapted ? '4/5' : '1/1' }}
                      >
                        {isLoadingSlide ? (
                          <div className="absolute inset-0 flex items-center justify-center">
                            <div className="h-5 w-5 animate-spin rounded-full border-2 border-primary border-t-transparent" />
                          </div>
                        ) : (
                          <img
                            src={displayUrl}
                            alt={`Slide ${idx + 1}`}
                            className="w-full h-full object-cover"
                            loading="lazy"
                          />
                        )}
                        <span className="absolute bottom-2 right-2 text-xs font-bold bg-black/60 text-white rounded px-1.5 py-0.5">
                          {idx + 1}
                        </span>
                      </div>
                      {adapted && !isLoadingSlide && (
                        <button
                          type="button"
                          onClick={() => openCarouselCrop(img)}
                          className="text-xs text-primary underline-offset-2 hover:underline"
                        >
                          {t('create.imagePreview.adjustCrop')}
                        </button>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          <form onSubmit={onSubmit} noValidate className="flex-1 space-y-6">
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
                <label htmlFor="content_id" className="block text-sm font-medium text-on-surface">
                  {t('create.fields.content')}
                </label>
                <select
                  id="content_id"
                  disabled={isPending || contentsLoading}
                  className="w-full rounded-lg border border-outline-variant bg-background px-3 py-2 text-sm text-on-surface focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary cursor-pointer disabled:opacity-50"
                  {...register('content_id')}
                >
                  <option value="">{t('create.fields.contentPlaceholder')}</option>
                  {eligibleContents.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.title}
                    </option>
                  ))}
                </select>
                {errors.content_id && (
                  <p className="text-xs text-red-400 mt-1">{errors.content_id.message}</p>
                )}
                {!contentsLoading && eligibleContents.length === 0 && (
                  <p className="text-xs text-amber-400 mt-1">{t('create.noEligibleContent')}</p>
                )}
              </div>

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
                {isPending ? t('create.submitting') : t('create.submit')}
              </Button>
              <Button type="button" variant="outline" onClick={onCancelClick} disabled={isPending}>
                {t('create.cancel')}
              </Button>
            </div>
          </form>

          {showPreview && !isCarousel && (
            <aside className="lg:w-64 shrink-0">
              <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                <ImageVariantPreview
                  platform={watchedPlatform}
                  imageUrl={selectedImage!.image_url}
                  variant={platformNeedsAdaptation(watchedPlatform) ? variant : null}
                  isLoading={variantLoading && platformNeedsAdaptation(watchedPlatform)}
                  onAdjustCrop={openCropModal}
                />
              </div>
            </aside>
          )}
        </div>
      </main>

      {cropModalOpen && cropTarget && (
        <ImageCropModal
          imageUrl={cropTarget.imageUrl}
          aspectRatio={4 / 5}
          onSave={handleAdjustCrop}
          onClose={closeCropModal}
          isSaving={variantLoading}
        />
      )}
    </div>
  );
}
