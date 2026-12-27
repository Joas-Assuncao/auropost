import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { cn } from '@lib/cn';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { Input } from '@components/input';
import { Select } from '@components/select';
import { ImageCarousel } from '@components/image-carousel';
import { CarouselSlides } from '@components/carousel-slides';
import { BackButton } from '@components/back-button';
import { IdeaBankSelector } from '@ui/pages/idea-bank/components/idea-bank-selector';
import { DURATION_OPTIONS, EMAIL_OBJECTIVES, WORD_COUNT_OPTIONS } from './schema';
import type { ContentGenerateModel } from './model';

type ContentGenerateViewProps = ContentGenerateModel;

export function ContentGenerateView({
  form,
  onSubmit,
  onBackClick,
  medium,
  setMedium,
  isPending,
  isPolling,
  isComplete,
  hasFailed,
  content,
  error,
  saveImageSelection,
  selectedWorkspaceId,
  isInternalAdmin,
  imageModelOptions,
  isSelectorOpen,
  ideaTemplate,
  openIdeaSelector,
  closeIdeaSelector,
  handleIdeaSelect,
  clearIdeaTemplate,
}: ContentGenerateViewProps) {
  const { t } = useTranslation('content');
  const { t: tIdea } = useTranslation('idea-bank');
  const { t: tApiErrors } = useTranslation('apiErrors');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const {
    register,
    watch,
    setValue,
    formState: { errors },
  } = form;

  const isBusy = isPending || isPolling;
  const contentType = watch('content_type');
  const withText = watch('with_text');
  const includeHeroImage = watch('include_hero_image');
  const storyboard = watch('storyboard');
  const imageModel = watch('image_model');

  const selectedImageModelOption = imageModelOptions.find((opt) => opt.id === imageModel);
  const showNoReferenceWarning =
    isInternalAdmin && !!imageModel && selectedImageModelOption?.supports_reference === false;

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
        <section className="mb-6 sm:mb-10" aria-label="Page header">
          <BackButton label={t('backButton')} onClick={onBackClick} className="mb-4" />
          <h2 className="text-2xl sm:text-3xl lg:text-4xl font-headline italic text-on-surface">
            {t('title')}
          </h2>
          <p className="text-on-surface-variant mt-1 sm:mt-2 text-xs sm:text-sm font-medium">
            {t('subtitle')}
          </p>
        </section>

        <div className="max-w-4xl">
          <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 sm:p-8">
            <form onSubmit={onSubmit} noValidate className="space-y-5">
              {error && (
                <div
                  role="alert"
                  className="rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400"
                >
                  {error}
                </div>
              )}

              <Input
                id="topic"
                type="text"
                label={t('form.topic.label')}
                placeholder={t('form.topic.placeholder')}
                error={errors.topic?.message}
                disabled={isBusy}
                {...register('topic')}
              />

              <div className="flex flex-col gap-2">
                <span className="text-sm font-medium text-on-surface">
                  {t('form.media.label')}
                </span>
                <div className="flex gap-2">
                  <Button
                    type="button"
                    variant={medium === 'visual' ? 'primary' : 'outline'}
                    disabled={isBusy}
                    ignoreGlobalBusy
                    onClick={() => {
                      setMedium('visual');
                      setValue('content_type', 'single');
                    }}
                    className="flex-1"
                  >
                    {t('form.media.visual')}
                  </Button>
                  <Button
                    type="button"
                    variant={medium === 'textual' ? 'primary' : 'outline'}
                    disabled={isBusy}
                    ignoreGlobalBusy
                    onClick={() => {
                      setMedium('textual');
                      setValue('content_type', 'blog_article');
                    }}
                    className="flex-1"
                  >
                    {t('form.media.textual')}
                  </Button>
                </div>
              </div>

              {medium === 'visual' && (
                <div className="flex flex-col gap-2">
                  <span className="text-sm font-medium text-on-surface">
                    {t('form.contentType.label')}
                  </span>
                  <div className="flex gap-2">
                    <Button
                      type="button"
                      variant={contentType === 'single' ? 'primary' : 'outline'}
                      disabled={isBusy}
                      ignoreGlobalBusy
                      onClick={() => setValue('content_type', 'single')}
                      className="flex-1"
                    >
                      {t('form.contentType.single')}
                    </Button>
                    <Button
                      type="button"
                      variant={contentType === 'carousel' ? 'primary' : 'outline'}
                      disabled={isBusy}
                      ignoreGlobalBusy
                      onClick={() => setValue('content_type', 'carousel')}
                      className="flex-1"
                    >
                      {t('form.contentType.carousel')}
                    </Button>
                  </div>
                </div>
              )}

              {medium === 'textual' && (
                <div className="flex flex-col gap-2">
                  <span className="text-sm font-medium text-on-surface">
                    {t('form.contentType.label')}
                  </span>
                  <div className="flex gap-2">
                    <Button
                      type="button"
                      variant={contentType === 'blog_article' ? 'primary' : 'outline'}
                      disabled={isBusy}
                      ignoreGlobalBusy
                      onClick={() => setValue('content_type', 'blog_article')}
                      className="flex-1"
                    >
                      {t('form.contentType.blogArticle')}
                    </Button>
                    <Button
                      type="button"
                      variant={contentType === 'email_campaign' ? 'primary' : 'outline'}
                      disabled={isBusy}
                      ignoreGlobalBusy
                      onClick={() => setValue('content_type', 'email_campaign')}
                      className="flex-1"
                    >
                      {t('form.contentType.emailCampaign')}
                    </Button>
                    <Button
                      type="button"
                      variant={contentType === 'video_script' ? 'primary' : 'outline'}
                      disabled={isBusy}
                      ignoreGlobalBusy
                      onClick={() => setValue('content_type', 'video_script')}
                      className="flex-1"
                    >
                      {t('form.contentType.videoScript')}
                    </Button>
                  </div>
                </div>
              )}

              {medium === 'textual' && contentType === 'blog_article' && (
                <div className="flex flex-col gap-4 rounded-lg border border-outline-variant bg-surface-container px-4 py-3">
                  <Input
                    id="target_keywords"
                    type="text"
                    label={t('form.targetKeywords.label')}
                    placeholder={t('form.targetKeywords.placeholder')}
                    disabled={isBusy}
                    {...register('target_keywords')}
                  />

                  <div className="flex flex-col gap-2">
                    <span className="text-sm text-on-surface">{t('form.wordCount.label')}</span>
                    <div className="flex gap-2">
                      {WORD_COUNT_OPTIONS.map((wc) => (
                        <Button
                          key={wc}
                          type="button"
                          variant={watch('word_count') === wc ? 'primary' : 'outline'}
                          disabled={isBusy}
                          ignoreGlobalBusy
                          onClick={() => setValue('word_count', wc)}
                          className="flex-1"
                        >
                          {t('form.wordCount.option', { count: wc })}
                        </Button>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {medium === 'textual' && contentType === 'email_campaign' && (
                <div className="flex flex-col gap-4 rounded-lg border border-outline-variant bg-surface-container px-4 py-3">
                  <div className="flex flex-col gap-2">
                    <span className="text-sm text-on-surface">{t('form.objective.label')}</span>
                    <div className="flex flex-wrap gap-2">
                      {EMAIL_OBJECTIVES.map((objective) => (
                        <Button
                          key={objective}
                          type="button"
                          variant={watch('objective') === objective ? 'primary' : 'outline'}
                          disabled={isBusy}
                          ignoreGlobalBusy
                          onClick={() => setValue('objective', objective)}
                          className="flex-1"
                        >
                          {t(`form.objective.${objective}`)}
                        </Button>
                      ))}
                    </div>
                  </div>

                  <div className="flex items-center justify-between gap-3">
                    <span className="text-sm text-on-surface">{t('form.includeHeroImage.label')}</span>
                    <button
                      type="button"
                      role="switch"
                      aria-checked={includeHeroImage}
                      disabled={isBusy}
                      onClick={() => setValue('include_hero_image', !includeHeroImage)}
                      className={cn(
                        'relative h-6 w-11 shrink-0 rounded-full transition-colors',
                        includeHeroImage ? 'bg-primary' : 'bg-outline-variant',
                      )}
                    >
                      <span
                        className={cn(
                          'absolute top-0.5 left-0.5 h-5 w-5 rounded-full bg-white transition-transform',
                          includeHeroImage && 'translate-x-5',
                        )}
                      />
                    </button>
                  </div>
                </div>
              )}

              {medium === 'textual' && contentType === 'video_script' && (
                <div className="flex flex-col gap-4 rounded-lg border border-outline-variant bg-surface-container px-4 py-3">
                  <div className="flex flex-col gap-2">
                    <span className="text-sm text-on-surface">{t('form.duration.label')}</span>
                    <div className="flex gap-2">
                      {DURATION_OPTIONS.map((duration) => (
                        <Button
                          key={duration}
                          type="button"
                          variant={watch('duration_s') === duration ? 'primary' : 'outline'}
                          disabled={isBusy}
                          ignoreGlobalBusy
                          onClick={() => setValue('duration_s', duration)}
                          className="flex-1"
                        >
                          {t('form.duration.option', { count: duration })}
                        </Button>
                      ))}
                    </div>
                  </div>

                  <div className="flex items-center justify-between gap-3">
                    <span className="text-sm text-on-surface">{t('form.storyboard.label')}</span>
                    <button
                      type="button"
                      role="switch"
                      aria-checked={storyboard}
                      disabled={isBusy}
                      onClick={() => setValue('storyboard', !storyboard)}
                      className={cn(
                        'relative h-6 w-11 shrink-0 rounded-full transition-colors',
                        storyboard ? 'bg-primary' : 'bg-outline-variant',
                      )}
                    >
                      <span
                        className={cn(
                          'absolute top-0.5 left-0.5 h-5 w-5 rounded-full bg-white transition-transform',
                          storyboard && 'translate-x-5',
                        )}
                      />
                    </button>
                  </div>
                </div>
              )}

              {medium === 'visual' && contentType === 'carousel' && (
                <div className="flex flex-col gap-4 rounded-lg border border-outline-variant bg-surface-container px-4 py-3">
                  <Input
                    id="slide_count"
                    type="number"
                    min={3}
                    max={7}
                    label={t('form.slideCount.label')}
                    error={errors.slide_count?.message}
                    disabled={isBusy}
                    {...register('slide_count', { valueAsNumber: true })}
                  />

                  <div className="flex items-center justify-between gap-3">
                    <span className="text-sm text-on-surface">
                      {withText ? t('form.withText.on') : t('form.withText.off')}
                    </span>
                    <button
                      type="button"
                      role="switch"
                      aria-checked={withText}
                      disabled={isBusy}
                      onClick={() => setValue('with_text', !withText)}
                      className={cn(
                        'relative h-6 w-11 shrink-0 rounded-full transition-colors',
                        withText ? 'bg-primary' : 'bg-outline-variant',
                      )}
                    >
                      <span
                        className={cn(
                          'absolute top-0.5 left-0.5 h-5 w-5 rounded-full bg-white transition-transform',
                          withText && 'translate-x-5',
                        )}
                      />
                    </button>
                  </div>
                </div>
              )}

              {isInternalAdmin && medium === 'visual' && (
                <div className="flex flex-col gap-2">
                  <Select
                    id="image_model"
                    label={t('form.imageModel.label')}
                    disabled={isBusy}
                    options={[
                      { value: '', label: t('form.imageModel.default') },
                      ...imageModelOptions.map((opt) => ({ value: opt.id, label: opt.label })),
                    ]}
                    {...register('image_model')}
                  />
                  {showNoReferenceWarning && (
                    <p className="text-xs text-amber-500">
                      {t('form.imageModel.noReferenceWarning')}
                    </p>
                  )}
                </div>
              )}

              {/* Idea Bank integration */}
              <div className="flex flex-col gap-2">
                <Button
                  type="button"
                  variant="outline"
                  onClick={openIdeaSelector}
                  disabled={isBusy}
                  ignoreGlobalBusy
                  className="flex items-center gap-2 w-full sm:w-auto"
                >
                  <span className="material-symbols-outlined text-base leading-none" aria-hidden="true">
                    lightbulb
                  </span>
                  {tIdea('selector.fetchIdeas')}
                </Button>

                {ideaTemplate && (
                  <div className="flex items-center gap-2 rounded-lg border border-outline-variant bg-surface-container px-3 py-2 text-sm text-on-surface">
                    <span className="flex-1 truncate">
                      {tIdea('selector.templateIndicator', { title: ideaTemplate.title })}
                    </span>
                    <button
                      type="button"
                      onClick={clearIdeaTemplate}
                      className="shrink-0 text-on-surface-variant hover:text-on-surface transition-colors"
                      aria-label={tIdea('selector.clearTemplate')}
                    >
                      <span className="material-symbols-outlined text-base leading-none" aria-hidden="true">
                        close
                      </span>
                    </button>
                  </div>
                )}
              </div>

              <Button
                type="submit"
                variant="primary"
                className="w-full mt-2"
                isLoading={isBusy}
                disabled={isBusy}
              >
                {isBusy ? t('form.submitting') : t('form.submit')}
              </Button>
            </form>
          </div>

          {isPolling && (
            <div
              role="status"
              aria-live="polite"
              className="mt-6 flex items-center gap-3 rounded-xl border border-outline-variant bg-surface-container-low/60 px-5 py-4 text-sm text-on-surface"
            >
              <div className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
              <span>{t('status.generating')}</span>
            </div>
          )}

          {hasFailed && (
            <div
              role="alert"
              className="mt-6 rounded-xl border border-red-800 bg-red-950/40 px-5 py-4 text-sm text-red-400"
            >
              {content?.failure_code
                ? tApiErrors(content.failure_code, { defaultValue: t('status.failed') })
                : t('status.failed')}
            </div>
          )}

          {isComplete && content && (
            <div className="mt-6 rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-6">
              <h3 className="text-lg font-semibold text-on-surface">{t('result.title')}</h3>

              <div>
                <p className="text-xs font-medium uppercase tracking-wider text-on-surface-variant mb-1">
                  {t('result.titleLabel')}
                </p>
                <p className="text-sm text-on-surface">{content.title}</p>
              </div>

              <div>
                <p className="text-xs font-medium uppercase tracking-wider text-on-surface-variant mb-1">
                  {t('result.captionLabel')}
                </p>
                <p className="text-sm text-on-surface whitespace-pre-wrap">{content.caption}</p>
              </div>

              {content.images.length > 0 && (
                <div>
                  <p className="text-xs font-medium uppercase tracking-wider text-on-surface-variant mb-3">
                    {t('images.title')}
                  </p>
                  {isInternalAdmin && (
                    <p className="text-xs text-on-surface-variant mb-3">
                      {t('images.modelUsed', {
                        models: [...new Set(content.images.map((img) => img.model))].join(', '),
                      })}
                    </p>
                  )}
                  {content.content_type === 'carousel' ? (
                    <CarouselSlides images={content.images} />
                  ) : (
                    <ImageCarousel
                      images={content.images}
                      onSaveSelection={saveImageSelection}
                    />
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </main>

      {/* Idea Bank Selector Modal */}
      <IdeaBankSelector
        open={isSelectorOpen}
        onClose={closeIdeaSelector}
        workspaceId={selectedWorkspaceId ?? ''}
        onSelect={handleIdeaSelect}
      />
    </div>
  );
}
