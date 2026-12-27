import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { cn } from '@lib/cn';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { ContentCover } from '@components/content-cover';
import type { PlanningPageModel } from './model';
import type { EditorialPlanItem } from '@services/planning/types';

const REJECT_PARTS = ['concept', 'caption', 'briefing'] as const;

function ItemCard({
  item,
  onApprove,
  onReject,
  isApproving,
}: {
  item: EditorialPlanItem;
  onApprove: (id: string) => void;
  onReject: (id: string) => void;
  isApproving: boolean;
}) {
  const { t } = useTranslation('planning');
  const content = item.content;
  const isApproved = item.approval_status === 'approved';
  const isGeneratingImage = content?.status === 'generating';
  const hasImage = !!content?.image_url;
  const needsImageBadges = content?.medium !== 'textual';

  return (
    <div className="rounded-xl border border-outline-variant bg-surface-container-low p-5 flex flex-col gap-4">
      <div className="flex items-center justify-between gap-2 flex-wrap">
        <span className="text-xs text-on-surface-variant">
          {t('item.planned_for')}{' '}
          <span className="font-medium text-on-surface">
            {new Date(item.planned_date + 'T12:00:00').toLocaleDateString(undefined, {
              day: 'numeric',
              month: 'long',
            })}
          </span>
        </span>
        {item.commemorative_date && (
          <span className="text-xs bg-secondary-container text-on-secondary-container rounded-full px-2 py-0.5">
            {item.commemorative_date.name}
          </span>
        )}
        {needsImageBadges && isApproved && !isGeneratingImage && hasImage && (
          <span className="text-xs bg-tertiary-container text-on-tertiary-container rounded-full px-2 py-0.5">
            {t('item.image_ready')}
          </span>
        )}
        {needsImageBadges && isApproved && isGeneratingImage && (
          <span className="text-xs bg-tertiary-container/60 text-on-tertiary-container rounded-full px-2 py-0.5 animate-pulse">
            {t('item.generating_image')}
          </span>
        )}
      </div>

      {hasImage && (
        <ContentCover
          imageUrl={content.image_url}
          contentType={content.content_type}
          medium={content.medium}
          status={content.status}
          title={content.title}
          excerpt={content.caption}
          size="lg"
          className="w-full aspect-square rounded-lg"
        />
      )}

      {content && (
        <div className="flex flex-col gap-3">
          {content.concept && (
            <div>
              <p className="text-xs text-on-surface-variant uppercase tracking-wide mb-1">{t('item.concept')}</p>
              <p className="text-sm text-on-surface">{content.concept}</p>
            </div>
          )}
          {content.caption && (
            <div>
              <p className="text-xs text-on-surface-variant uppercase tracking-wide mb-1">{t('item.caption')}</p>
              <p className="text-sm text-on-surface-variant">{content.caption}</p>
            </div>
          )}
          {content.creative_brief && (
            <div>
              <p className="text-xs text-on-surface-variant uppercase tracking-wide mb-1">{t('item.briefing')}</p>
              <p className="text-sm text-on-surface-variant italic">{content.creative_brief}</p>
            </div>
          )}
        </div>
      )}

      {item.rationale && (
        <p className="text-xs text-on-surface-variant border-t border-outline-variant pt-3">{item.rationale}</p>
      )}

      {!isApproved && (
        <div className="flex gap-2 pt-1">
          <button
            onClick={() => onApprove(item.id)}
            disabled={isApproving}
            className={cn(
              'flex-1 py-2 rounded-lg text-sm font-medium transition-colors',
              'bg-indigo-600 hover:bg-indigo-500 text-white disabled:opacity-50',
            )}
          >
            {t('item.approve')}
          </button>
          <button
            onClick={() => onReject(item.id)}
            className="flex-1 py-2 rounded-lg text-sm font-medium border border-outline text-on-surface hover:bg-surface-container-high transition-colors"
          >
            {t('item.reject')}
          </button>
        </div>
      )}

      {isApproved && (
        <div className="text-center text-xs text-tertiary font-medium py-1">
          ✓ {t('item.approved')}
        </div>
      )}
    </div>
  );
}

function RejectModal({ model }: { model: PlanningPageModel }) {
  const { t } = useTranslation('planning');
  const { rejectModal, closeRejectModal, toggleRejectPart, setRejectNote, handleRejectConfirm, isRejecting } = model;
  if (!rejectModal) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="bg-neutral-900 border border-neutral-700 rounded-2xl p-6 w-full max-w-sm flex flex-col gap-4">
        <h2 className="text-lg font-semibold text-white">{t('reject_modal.title')}</h2>
        <p className="text-sm text-neutral-400">{t('reject_modal.description')}</p>

        <div className="flex flex-col gap-2">
          {REJECT_PARTS.map((part) => (
            <label key={part} className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={rejectModal.parts.includes(part)}
                onChange={() => toggleRejectPart(part)}
                className="w-4 h-4 accent-indigo-500"
              />
              <span className="text-sm text-neutral-200">
                {t(`reject_modal.parts.${part}` as const)}
              </span>
            </label>
          ))}
        </div>

        <textarea
          value={rejectModal.note}
          onChange={(e) => setRejectNote(e.target.value)}
          placeholder={t('reject_modal.note_placeholder')}
          rows={3}
          className="w-full bg-neutral-800 border border-neutral-700 rounded-lg px-3 py-2 text-sm text-white placeholder-neutral-500 resize-none focus:outline-none focus:ring-1 focus:ring-indigo-500"
        />

        <div className="flex gap-2">
          <button
            onClick={closeRejectModal}
            className="flex-1 py-2 rounded-lg text-sm border border-neutral-700 text-neutral-300 hover:bg-neutral-800 transition-colors"
          >
            {t('reject_modal.cancel')}
          </button>
          <button
            onClick={handleRejectConfirm}
            disabled={rejectModal.parts.length === 0 || isRejecting}
            className="flex-1 py-2 rounded-lg text-sm font-medium bg-indigo-600 hover:bg-indigo-500 text-white disabled:opacity-50 transition-colors"
          >
            {t('reject_modal.confirm')}
          </button>
        </div>
      </div>
    </div>
  );
}

function ReplanModal({ model }: { model: PlanningPageModel }) {
  const { t } = useTranslation('planning');
  const { replanModalOpen, replanFeedback, setReplanFeedback, closeReplanModal, handleReplanConfirm, isReplanning } =
    model;
  if (!replanModalOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="bg-neutral-900 border border-neutral-700 rounded-2xl p-6 w-full max-w-sm flex flex-col gap-4">
        <h2 className="text-lg font-semibold text-white">{t('replan_modal.title')}</h2>
        <p className="text-sm text-neutral-400">{t('replan_modal.description')}</p>

        <textarea
          value={replanFeedback}
          onChange={(e) => setReplanFeedback(e.target.value)}
          placeholder={t('replan_modal.feedback_placeholder')}
          rows={4}
          maxLength={1000}
          className="w-full bg-neutral-800 border border-neutral-700 rounded-lg px-3 py-2 text-sm text-white placeholder-neutral-500 resize-none focus:outline-none focus:ring-1 focus:ring-indigo-500"
        />

        <div className="flex gap-2">
          <button
            onClick={closeReplanModal}
            className="flex-1 py-2 rounded-lg text-sm border border-neutral-700 text-neutral-300 hover:bg-neutral-800 transition-colors"
          >
            {t('replan_modal.cancel')}
          </button>
          <button
            onClick={handleReplanConfirm}
            disabled={!replanFeedback.trim() || isReplanning}
            className="flex-1 py-2 rounded-lg text-sm font-medium bg-indigo-600 hover:bg-indigo-500 text-white disabled:opacity-50 transition-colors"
          >
            {t('replan_modal.confirm')}
          </button>
        </div>
      </div>
    </div>
  );
}

export function PlanningPageView({ model }: { model: PlanningPageModel }) {
  const { t } = useTranslation('planning');
  const { plan, isLoading, handleApprove, openRejectModal, isApproving, canReplan, openReplanModal } = model;
  const [sidebarOpen, setSidebarOpen] = useState(false);

  let content: React.ReactNode;

  if (isLoading) {
    content = (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-500" />
      </div>
    );
  } else if (!plan || plan.status === 'failed') {
    content = (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3 text-center px-4">
        <span className="material-symbols-outlined text-4xl text-neutral-600">edit_calendar</span>
        <h2 className="text-lg font-semibold text-white">{t('empty.title')}</h2>
        <p className="text-sm text-neutral-400 max-w-xs">{t('empty.description')}</p>
      </div>
    );
  } else if (plan.status === 'expired') {
    content = (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3 text-center px-4">
        <span className="material-symbols-outlined text-4xl text-neutral-600">event_busy</span>
        <h2 className="text-lg font-semibold text-white">{t('empty.expired_title')}</h2>
        <p className="text-sm text-neutral-400 max-w-xs">{t('empty.expired_description')}</p>
      </div>
    );
  } else if (plan.status === 'generating' || plan.status === 'pending') {
    content = (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-500" />
        <p className="text-sm text-neutral-400">{t('status.generating')}</p>
      </div>
    );
  } else {
    content = (
      <>
        <div className="px-4 pb-10 max-w-2xl mx-auto">
          <div className="py-6 flex flex-col gap-1">
            <h1 className="text-xl font-bold text-white">{plan.title || t('title')}</h1>
            {plan.summary && <p className="text-sm text-neutral-400">{plan.summary}</p>}
            <p className="text-xs text-neutral-500 mt-1">
              {new Date(plan.period_start + 'T12:00:00').toLocaleDateString(undefined, { day: 'numeric', month: 'short' })}
              {' – '}
              {new Date(plan.period_end + 'T12:00:00').toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })}
            </p>
          </div>

          {canReplan && (
            <div className="mb-4 rounded-xl border border-indigo-500/30 bg-indigo-500/10 p-4 flex flex-col sm:flex-row sm:items-center gap-3 justify-between">
              <p className="text-sm text-indigo-200">{t('replan_banner.description')}</p>
              <button
                onClick={openReplanModal}
                className="shrink-0 py-2 px-4 rounded-lg text-sm font-medium bg-indigo-600 hover:bg-indigo-500 text-white transition-colors"
              >
                {t('replan_banner.action')}
              </button>
            </div>
          )}

          <div className="flex flex-col gap-4">
            {plan.items?.map((item) => (
              <ItemCard
                key={item.id}
                item={item}
                onApprove={handleApprove}
                onReject={openRejectModal}
                isApproving={isApproving}
              />
            ))}
          </div>
        </div>
        <RejectModal model={model} />
        <ReplanModal model={model} />
      </>
    );
  }

  return (
    <div className="min-h-screen bg-surface-container-lowest">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <TopBar hasUnreadNotifications={false} onMenuClick={() => setSidebarOpen(true)} />
      <main className="lg:ml-64 mt-16 p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-4rem)] overflow-y-auto">
        {content}
      </main>
    </div>
  );
}
