import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from '@tanstack/react-router';
import { useFormatDate } from '@/lib/use-format-date';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { Select } from '@components/select';
import { ImageCarousel } from '@components/image-carousel';
import { CarouselSlides } from '@components/carousel-slides';
import { BackButton } from '@components/back-button';
import { ContentCover } from '@components/content-cover';
import type { ExportFormat } from '@services/content';
import type { SimilarContent } from '@services/content/types';
import { EmailActions } from './components/email-actions';
import { EmailPreview } from './components/email-preview';
import { MarkdownBody } from './components/markdown-body';
import { SeoReportPanel } from './components/seo-report-panel';
import { SubjectVariants } from './components/subject-variants';
import { VideoTimeline } from './components/video-timeline';
import type { ContentDetailsPageModel } from './model';

type ContentDetailsViewProps = ContentDetailsPageModel;

const STATUS_COLORS: Record<string, string> = {
  generating: 'bg-yellow-500/15 text-yellow-400',
  draft: 'bg-blue-500/15 text-blue-400',
  review: 'bg-purple-500/15 text-purple-400',
  approved: 'bg-green-500/15 text-green-400',
  ready: 'bg-emerald-500/15 text-emerald-400',
  failed: 'bg-red-500/15 text-red-400',
};

function SimilarContentsModal({
  items,
  workspaceId,
  onClose,
}: {
  items: SimilarContent[];
  workspaceId: string;
  onClose: () => void;
}) {
  const { t } = useTranslation('content');
  const formatDate = useFormatDate();
  const navigate = useNavigate();

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={t('details.similarModalTitle')}
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
      onClick={onClose}
    >
      <div
        className="w-full max-w-md rounded-2xl border border-outline-variant bg-surface-container-low p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-base font-semibold text-on-surface">
            {t('details.similarModalTitle')}
          </h3>
          <button
            onClick={onClose}
            className="text-on-surface-variant hover:text-on-surface transition-colors text-sm"
            aria-label={t('details.similarModalClose')}
          >
            ✕
          </button>
        </div>
        <ul className="space-y-3">
          {items.map((item) => (
            <li
              key={item.id}
              className="flex items-center gap-3 rounded-xl border border-outline-variant bg-background p-3"
            >
              <ContentCover
                imageUrl={item.thumbnail_url}
                contentType={item.content_type}
                medium={item.medium}
                title={item.title}
                size="sm"
                className="h-12 w-12 shrink-0 rounded-lg"
              />
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-on-surface truncate">{item.title}</p>
                <p className="text-xs text-on-surface-variant">{formatDate(new Date(item.created_at))}</p>
              </div>
              <button
                onClick={() => {
                  onClose();
                  navigate({
                    to: '/workspaces/$workspaceId/contents/$contentId',
                    params: { workspaceId, contentId: item.id },
                  });
                }}
                className="shrink-0 text-xs font-medium text-primary hover:underline"
              >
                {t('details.similarModalViewPost')}
              </button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

export function ContentDetailsView({
  content,
  isLoading,
  hasFailed,
  isPolling,
  isReady,
  canMarkReady,
  canSchedule,
  canEdit,
  isMarkingReady,
  isEditing,
  editTitle,
  editCaption,
  editError,
  isSavingEdit,
  isRegenPanelOpen,
  regenInstructions,
  regenImageModel,
  isInternalAdmin,
  imageModelOptions,
  regenError,
  isRegenerating,
  isRetrying,
  selectedImages,
  allImages,
  selectedSubjectIndex,
  markReadyError,
  isExporting,
  exportError,
  onExport,
  setEditTitle,
  setEditCaption,
  setRegenInstructions,
  setRegenImageModel,
  onMarkReady,
  onSelectSubject,
  onScheduleClick,
  onRetry,
  onBackClick,
  onStartEdit,
  onCancelEdit,
  onSaveEdit,
  saveImageSelection,
  onOpenRegenPanel,
  onCancelRegen,
  onRegenerateImages,
}: ContentDetailsViewProps) {
  const { t } = useTranslation('content');
  const formatDate = useFormatDate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [similarModalOpen, setSimilarModalOpen] = useState(false);

  const similarContents = content?.similar_contents ?? [];

  const displayImages = selectedImages.length > 0 ? selectedImages : allImages;
  const isCarousel = content?.content_type === 'carousel';
  const isOrderedFrameSet = isCarousel || content?.content_type === 'video_script';
  const canSelectImages = canEdit && !isEditing && allImages.length > 0 && !isOrderedFrameSet;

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
          <BackButton label={t('details.backButton')} onClick={onBackClick} />

          <div className="flex flex-wrap items-center gap-3">
            {hasFailed && (
              <Button variant="outline" onClick={onRetry} disabled={isRetrying}>
                {isRetrying ? t('details.retrying') : t('details.retryButton')}
              </Button>
            )}
            {canEdit && !isEditing && (
              <Button variant="outline" onClick={onStartEdit}>
                {t('details.editButton')}
              </Button>
            )}
            {canSchedule && (
              <Button variant="outline" onClick={onScheduleClick}>
                {t('details.scheduleButton')}
              </Button>
            )}
            {canMarkReady && (
              <Button variant="primary" onClick={onMarkReady} disabled={isMarkingReady || isSavingEdit}>
                {isMarkingReady || isSavingEdit ? t('details.markingReady') : t('details.markReadyButton')}
              </Button>
            )}
            {isReady && (
              <span className="text-xs font-bold text-emerald-400 bg-emerald-500/15 px-3 py-1.5 rounded-full">
                {t('details.readyBadge')}
              </span>
            )}
          </div>
        </section>

        {markReadyError && (
          <div role="alert" className="mb-4 rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400">
            {t('details.markReadyError')}
          </div>
        )}

        {isLoading && (
          <div role="status" aria-live="polite" className="flex items-center gap-3 text-sm text-on-surface-variant">
            <div className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
            <span>{t('list.loading')}</span>
          </div>
        )}

        {isPolling && content && (
          <div role="status" aria-live="polite" className="mb-4 flex items-center gap-3 text-sm text-yellow-400 bg-yellow-500/10 border border-yellow-800 rounded-lg px-4 py-3">
            <div className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-yellow-800 border-t-yellow-400" />
            <span>{t('status.generating')}</span>
          </div>
        )}

        {hasFailed && (
          <div role="alert" className="mb-4 rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400">
            {t('status.failed')}
          </div>
        )}

        {content && !isLoading && (
          <div className="max-w-3xl space-y-6">
            <div className="flex items-start gap-3">
              <div className="flex-1">
                <h1 className="text-2xl sm:text-3xl font-headline italic text-on-surface">
                  {content.title}
                </h1>
                <div className="flex items-center gap-3 mt-2 flex-wrap">
                  <span
                    className={`text-[0.625rem] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full ${STATUS_COLORS[content.status] ?? 'bg-surface-container-high text-on-surface'}`}
                  >
                    {t(`list.status.${content.status}`)}
                  </span>
                  <span className="text-xs text-on-surface-variant">
                    {formatDate(new Date(content.created_at))}
                  </span>
                  {similarContents.length > 0 && (
                    <button
                      onClick={() => setSimilarModalOpen(true)}
                      className="text-[0.625rem] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-amber-500/15 text-amber-400 hover:bg-amber-500/25 transition-colors cursor-pointer"
                    >
                      ⚠ {t('details.similarBadge', { count: similarContents.length })}
                    </button>
                  )}
                </div>
              </div>
            </div>

            {allImages.length > 0 && (
              <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                <div className="flex items-center justify-between gap-3 mb-4">
                  <h2 className="text-base font-semibold text-on-surface">
                    {t('details.images')}
                  </h2>
                  {canSelectImages && !isRegenPanelOpen && (
                    <Button
                      variant="outline"
                      onClick={onOpenRegenPanel}
                      disabled={isRegenerating}
                    >
                      {t('details.regenerateImagesButton')}
                    </Button>
                  )}
                </div>

                {isRegenPanelOpen && (
                  <div className="mb-4 rounded-xl border border-outline-variant bg-background p-4 space-y-3">
                    {regenError && (
                      <div
                        role="alert"
                        className="rounded-lg border border-red-800 bg-red-950/50 px-3 py-2 text-xs text-red-400"
                      >
                        {t('details.regenerateImagesError')}
                      </div>
                    )}
                    <div className="space-y-1.5">
                      <label
                        htmlFor="regen-instructions"
                        className="block text-sm font-medium text-on-surface"
                      >
                        {t('details.regenerateImagesInstructionsLabel')}
                      </label>
                      <textarea
                        id="regen-instructions"
                        rows={3}
                        value={regenInstructions}
                        onChange={(e) => setRegenInstructions(e.target.value)}
                        disabled={isRegenerating}
                        placeholder={t('details.regenerateImagesInstructionsPlaceholder')}
                        className="w-full rounded-lg border border-outline-variant bg-background px-3 py-2 text-sm text-on-surface focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary disabled:opacity-50 resize-none"
                      />
                      <p className="text-xs text-on-surface-variant">
                        {t('details.regenerateImagesHint')}
                      </p>
                    </div>
                    {isInternalAdmin && (
                      <Select
                        id="regen-image-model"
                        label={t('form.imageModel.label')}
                        disabled={isRegenerating}
                        value={regenImageModel}
                        onChange={(e) => setRegenImageModel(e.target.value)}
                        options={[
                          { value: '', label: t('form.imageModel.default') },
                          ...imageModelOptions.map((opt) => ({ value: opt.id, label: opt.label })),
                        ]}
                      />
                    )}
                    <div className="flex gap-3">
                      <Button variant="primary" onClick={onRegenerateImages} disabled={isRegenerating}>
                        {isRegenerating
                          ? t('details.regeneratingImages')
                          : t('details.regenerateImagesSubmit')}
                      </Button>
                      <Button variant="outline" onClick={onCancelRegen} disabled={isRegenerating}>
                        {t('details.regenerateImagesCancel')}
                      </Button>
                    </div>
                  </div>
                )}

                {isOrderedFrameSet ? (
                  <CarouselSlides images={allImages} />
                ) : canSelectImages ? (
                  <ImageCarousel
                    images={allImages}
                    onSaveSelection={saveImageSelection}
                  />
                ) : (
                  <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                    {displayImages.map((img) => (
                      <div key={img.id} className="relative rounded-xl overflow-hidden aspect-square bg-surface-container-highest">
                        <img
                          src={img.image_url}
                          alt=""
                          className="w-full h-full object-contain"
                        />
                        {img.selected && (
                          <div className="absolute top-2 right-2 bg-primary rounded-full p-0.5">
                            <span className="material-symbols-outlined text-sm text-white">check</span>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {isEditing ? (
              <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-4">
                <h2 className="text-base font-semibold text-on-surface">
                  {t('details.editFormTitle')}
                </h2>
                {editError && (
                  <div
                    role="alert"
                    className="rounded-lg border border-red-800 bg-red-950/50 px-3 py-2 text-xs text-red-400"
                  >
                    {t('details.editError')}
                  </div>
                )}
                <div className="space-y-1.5">
                  <label htmlFor="edit-title" className="block text-sm font-medium text-on-surface">
                    {t('details.titleLabel')}
                  </label>
                  <input
                    id="edit-title"
                    type="text"
                    value={editTitle}
                    onChange={(e) => setEditTitle(e.target.value)}
                    disabled={isSavingEdit}
                    className="w-full rounded-lg border border-outline-variant bg-background px-3 py-2 text-sm text-on-surface focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary disabled:opacity-50"
                  />
                </div>
                <div className="space-y-1.5">
                  <label htmlFor="edit-caption" className="block text-sm font-medium text-on-surface">
                    {t('details.caption')}
                  </label>
                  <textarea
                    id="edit-caption"
                    rows={6}
                    value={editCaption}
                    onChange={(e) => setEditCaption(e.target.value)}
                    disabled={isSavingEdit}
                    className="w-full rounded-lg border border-outline-variant bg-background px-3 py-2 text-sm text-on-surface focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary disabled:opacity-50 resize-none"
                  />
                </div>
                <div className="flex gap-3">
                  <Button variant="primary" onClick={onSaveEdit} disabled={isSavingEdit}>
                    {isSavingEdit ? t('details.saving') : t('details.saveEdit')}
                  </Button>
                  <Button variant="outline" onClick={onCancelEdit} disabled={isSavingEdit}>
                    {t('details.cancelEdit')}
                  </Button>
                </div>
              </div>
            ) : (
              content.content_type !== 'blog_article' &&
              content.content_type !== 'email_campaign' &&
              content.caption && (
                <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                  <h2 className="text-base font-semibold text-on-surface mb-3">
                    {t('details.caption')}
                  </h2>
                  <p className="text-sm text-on-surface whitespace-pre-wrap leading-relaxed">
                    {content.caption}
                  </p>
                </div>
              )
            )}

            {content.content_type === 'blog_article' && !isEditing && content.body && (
              <>
                {content.caption && (
                  <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                    <h2 className="text-base font-semibold text-on-surface mb-3">
                      {t('details.excerpt')}
                    </h2>
                    <p className="text-sm text-on-surface whitespace-pre-wrap leading-relaxed">
                      {content.caption}
                    </p>
                  </div>
                )}

                {content.doc_metadata?.seo && (
                  <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                    <h2 className="text-base font-semibold text-on-surface mb-3">
                      {t('details.seo.title')}
                    </h2>
                    <SeoReportPanel seo={content.doc_metadata.seo} />
                  </div>
                )}

                <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                  <div className="flex items-center justify-between gap-3 mb-4 flex-wrap">
                    <h2 className="text-base font-semibold text-on-surface">
                      {t('details.articleBody')}
                    </h2>
                    <div className="flex gap-2">
                      {(['md', 'txt', 'html'] as ExportFormat[]).map((format) => (
                        <Button
                          key={format}
                          variant="outline"
                          disabled={isExporting}
                          onClick={() => onExport(format)}
                          className="flex items-center gap-1.5"
                        >
                          <span className="material-symbols-outlined text-base leading-none" aria-hidden="true">
                            download
                          </span>
                          {t(`details.export.${format}`)}
                        </Button>
                      ))}
                    </div>
                  </div>
                  {exportError && (
                    <div
                      role="alert"
                      className="mb-4 rounded-lg border border-red-800 bg-red-950/50 px-3 py-2 text-xs text-red-400"
                    >
                      {t('details.export.error')}
                    </div>
                  )}
                  <MarkdownBody markdown={content.body} />
                </div>
              </>
            )}

            {content.content_type === 'email_campaign' && content.doc_metadata?.subject && (
              <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                <SubjectVariants
                  subject={content.doc_metadata.subject}
                  variants={content.doc_metadata.subject_variants ?? []}
                  selectedIndex={selectedSubjectIndex}
                  onSelect={onSelectSubject}
                />
              </div>
            )}

            {content.content_type === 'email_campaign' && !isEditing && content.doc_metadata?.html && (
              <>
                <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                  <h2 className="text-base font-semibold text-on-surface mb-1">
                    {t('details.emailActions.title')}
                  </h2>
                  <p className="text-xs text-on-surface-variant mb-4">
                    {t('details.emailActions.subtitle')}
                  </p>
                  <EmailActions
                    html={content.doc_metadata.html}
                    subject={content.doc_metadata.subject ?? content.title}
                    plainText={content.doc_metadata.plain_text ?? ''}
                  />
                </div>

                <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                  <div className="flex items-center justify-between gap-3 mb-4 flex-wrap">
                    <h2 className="text-base font-semibold text-on-surface">
                      {t('details.emailPreview.title')}
                    </h2>
                    <Button
                      variant="outline"
                      disabled={isExporting}
                      onClick={() => onExport('html')}
                      className="flex items-center gap-1.5"
                    >
                      <span className="material-symbols-outlined text-base leading-none" aria-hidden="true">
                        download
                      </span>
                      {t('details.export.html')}
                    </Button>
                  </div>
                  {exportError && (
                    <div
                      role="alert"
                      className="mb-4 rounded-lg border border-red-800 bg-red-950/50 px-3 py-2 text-xs text-red-400"
                    >
                      {t('details.export.error')}
                    </div>
                  )}
                  <EmailPreview html={content.doc_metadata.html} />
                </div>
              </>
            )}

            {content.content_type === 'video_script' && content.doc_metadata?.beats && (
              <>
                <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
                  <div className="flex items-center justify-between gap-3 mb-4 flex-wrap">
                    <h2 className="text-base font-semibold text-on-surface">
                      {t('details.videoTimeline.title')}
                    </h2>
                    <div className="flex gap-2">
                      {(['md', 'txt'] as ExportFormat[]).map((format) => (
                        <Button
                          key={format}
                          variant="outline"
                          disabled={isExporting}
                          onClick={() => onExport(format)}
                          className="flex items-center gap-1.5"
                        >
                          <span className="material-symbols-outlined text-base leading-none" aria-hidden="true">
                            download
                          </span>
                          {t(`details.export.${format}`)}
                        </Button>
                      ))}
                    </div>
                  </div>
                  {exportError && (
                    <div
                      role="alert"
                      className="mb-4 rounded-lg border border-red-800 bg-red-950/50 px-3 py-2 text-xs text-red-400"
                    >
                      {t('details.export.error')}
                    </div>
                  )}
                  {content.doc_metadata.concept && (
                    <p className="text-sm text-on-surface-variant mb-4">{content.doc_metadata.concept}</p>
                  )}
                  <VideoTimeline beats={content.doc_metadata.beats} />
                </div>

                <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-3">
                  {content.doc_metadata.cta?.label && (
                    <p className="text-sm text-on-surface">
                      <span className="font-semibold">{t('details.videoTimeline.cta')}:</span>{' '}
                      {content.doc_metadata.cta.label}
                    </p>
                  )}
                  {content.doc_metadata.hashtags && content.doc_metadata.hashtags.length > 0 && (
                    <p className="text-sm text-on-surface-variant">
                      {content.doc_metadata.hashtags.map((tag) => `#${tag}`).join(' ')}
                    </p>
                  )}
                  {content.doc_metadata.audio_suggestion && (
                    <p className="text-sm text-on-surface-variant">
                      <span className="font-semibold text-on-surface">
                        {t('details.videoTimeline.audioSuggestion')}:
                      </span>{' '}
                      {content.doc_metadata.audio_suggestion}
                    </p>
                  )}
                </div>
              </>
            )}
          </div>
        )}
      </main>

      {similarModalOpen && similarContents.length > 0 && (
        <SimilarContentsModal
          items={similarContents}
          workspaceId={content?.workspace_id ?? ''}
          onClose={() => setSimilarModalOpen(false)}
        />
      )}
    </div>
  );
}
