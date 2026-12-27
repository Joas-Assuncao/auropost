import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import type { TFunction } from 'i18next';
import { Button } from '@components/button';
import { useApproversList } from '@services/approval/hooks/use-approvers-list';
import { useAssignApprovers } from '@services/approval/hooks/use-assign-approvers';
import { useApprovalHistory } from '@services/approval/hooks/use-approval-history';
import { useCreateExternalLink } from '@services/approval/hooks/use-create-external-link';
import type { ApprovalEvent } from '@services/approval/types';

type ApprovalT = TFunction<'approval'>;

interface ApprovalSectionProps {
  scheduleId: string;
  status: string;
}

export function ApprovalSection({ scheduleId, status }: ApprovalSectionProps) {
  const { t } = useTranslation('approval');
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [showLinkModal, setShowLinkModal] = useState(false);
  const [generatedUrl, setGeneratedUrl] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  const { approvers } = useApproversList(scheduleId);
  const { events } = useApprovalHistory(scheduleId);
  const assign = useAssignApprovers(scheduleId);
  const createLink = useCreateExternalLink(scheduleId);

  const isPending = status === 'pending_approval';

  return (
    <div className="space-y-4">
      {isPending && (
        <>
          <ApproversCard
            approvers={approvers}
            onAdd={() => setShowAssignModal(true)}
            t={t}
          />
          <ExternalLinkCard
            onGenerate={() => setShowLinkModal(true)}
            t={t}
          />
        </>
      )}

      <HistoryCard events={events} t={t} />

      {showAssignModal && (
        <AssignModal
          onClose={() => setShowAssignModal(false)}
          onSubmit={(ids) => {
            assign.mutate(ids, { onSuccess: () => setShowAssignModal(false) });
          }}
          isPending={assign.isPending}
          t={t}
        />
      )}

      {showLinkModal && !generatedUrl && (
        <ExternalLinkModal
          onClose={() => setShowLinkModal(false)}
          onSubmit={(payload) => {
            createLink.mutate(payload, {
              onSuccess: (data) => {
                setGeneratedUrl(data.portal_url);
              },
            });
          }}
          isPending={createLink.isPending}
          t={t}
        />
      )}

      {generatedUrl && (
        <GeneratedLinkModal
          url={generatedUrl}
          copied={copied}
          onCopy={() => {
            navigator.clipboard.writeText(generatedUrl);
            setCopied(true);
          }}
          onClose={() => {
            setGeneratedUrl(null);
            setShowLinkModal(false);
            setCopied(false);
          }}
          t={t}
        />
      )}
    </div>
  );
}

function ApproversCard({
  approvers,
  onAdd,
  t,
}: {
  approvers: { id: string; user_name: string; user_email: string }[];
  onAdd: () => void;
  t: ApprovalT;
}) {
  return (
    <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-on-surface">{t('approvers.title')}</h2>
        <Button variant="outline" onClick={onAdd}>
          {t('approvers.add')}
        </Button>
      </div>
      {approvers.length === 0 ? (
        <p className="text-sm text-on-surface-variant">{t('approvers.empty')}</p>
      ) : (
        <ul className="space-y-2">
          {approvers.map((a) => (
            <li key={a.id} className="text-sm text-on-surface flex items-center gap-2">
              <span className="h-2 w-2 rounded-full bg-primary shrink-0" />
              <span>{a.user_name}</span>
              <span className="text-on-surface-variant text-xs">{a.user_email}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function ExternalLinkCard({ onGenerate, t }: { onGenerate: () => void; t: ApprovalT }) {
  return (
    <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-on-surface">{t('externalLink.title')}</h2>
        <Button variant="outline" onClick={onGenerate}>
          {t('externalLink.generate')}
        </Button>
      </div>
    </div>
  );
}

function HistoryCard({ events, t }: { events: ApprovalEvent[]; t: ApprovalT }) {
  if (events.length === 0) return null;

  return (
    <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-3">
      <h2 className="text-base font-semibold text-on-surface">{t('history.title')}</h2>
      <ul className="space-y-3">
        {events.map((ev) => {
          const actorName =
            ev.actor_user_name ?? ev.actor_external_name ?? ev.actor_external_email ?? '—';
          return (
            <li key={ev.id} className="flex items-start gap-3 text-sm">
              <span className="mt-1.5 h-2 w-2 rounded-full bg-surface-container-high shrink-0" />
              <div>
                <span className="text-on-surface font-medium">
                  {t(`history.events.${ev.event_type}`)}
                </span>
                <span className="text-on-surface-variant ml-2">
                  {actorName}
                  {ev.actor_type === 'external_client' && (
                    <span className="ml-1 text-xs">(externo)</span>
                  )}
                </span>
                {ev.note && (
                  <p className="text-xs text-on-surface-variant mt-0.5 italic">{ev.note}</p>
                )}
                <p className="text-xs text-on-surface-variant mt-0.5">
                  {new Date(ev.created_at).toLocaleString()}
                </p>
              </div>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

function AssignModal({
  onClose,
  onSubmit,
  isPending,
  t,
}: {
  onClose: () => void;
  onSubmit: (ids: string[]) => void;
  isPending: boolean;
  t: ApprovalT;
}) {
  const [userIdsInput, setUserIdsInput] = useState('');

  return (
    <Modal onClose={onClose}>
      <h3 className="text-base font-semibold text-on-surface mb-4">{t('approvers.addModal.title')}</h3>
      <p className="text-xs text-on-surface-variant mb-2">IDs dos usuários (separados por vírgula):</p>
      <textarea
        className="w-full rounded-lg border border-outline-variant bg-surface-container px-3 py-2 text-sm text-on-surface focus:outline-none focus:ring-1 focus:ring-primary resize-none"
        rows={3}
        value={userIdsInput}
        onChange={(e) => setUserIdsInput(e.target.value)}
        placeholder="uuid1, uuid2, ..."
      />
      <div className="flex gap-3 mt-4">
        <Button
          variant="primary"
          onClick={() => {
            const ids = userIdsInput.split(',').map((s) => s.trim()).filter(Boolean);
            onSubmit(ids);
          }}
          disabled={isPending || !userIdsInput.trim()}
        >
          {isPending ? t('approvers.addModal.submitting') : t('approvers.addModal.submit')}
        </Button>
        <Button variant="outline" onClick={onClose} disabled={isPending}>
          {t('approvers.addModal.cancel')}
        </Button>
      </div>
    </Modal>
  );
}

function ExternalLinkModal({
  onClose,
  onSubmit,
  isPending,
  t,
}: {
  onClose: () => void;
  onSubmit: (payload: { expires_in_days: number; client_email?: string; client_name?: string }) => void;
  isPending: boolean;
  t: ApprovalT;
}) {
  const [clientEmail, setClientEmail] = useState('');
  const [clientName, setClientName] = useState('');
  const [expiresInDays, setExpiresInDays] = useState(7);

  return (
    <Modal onClose={onClose}>
      <h3 className="text-base font-semibold text-on-surface mb-4">{t('externalLink.modal.title')}</h3>

      <div className="space-y-3">
        <div>
          <label className="block text-xs text-on-surface-variant mb-1">{t('externalLink.modal.clientEmail')}</label>
          <input
            type="email"
            value={clientEmail}
            onChange={(e) => setClientEmail(e.target.value)}
            placeholder={t('externalLink.modal.clientEmailPlaceholder')}
            className="w-full rounded-lg border border-outline-variant bg-surface-container px-3 py-2 text-sm text-on-surface placeholder-slate-600 focus:outline-none focus:ring-1 focus:ring-primary"
          />
        </div>
        <div>
          <label className="block text-xs text-on-surface-variant mb-1">{t('externalLink.modal.clientName')}</label>
          <input
            type="text"
            value={clientName}
            onChange={(e) => setClientName(e.target.value)}
            placeholder={t('externalLink.modal.clientNamePlaceholder')}
            className="w-full rounded-lg border border-outline-variant bg-surface-container px-3 py-2 text-sm text-on-surface placeholder-slate-600 focus:outline-none focus:ring-1 focus:ring-primary"
          />
        </div>
        <div>
          <label className="block text-xs text-on-surface-variant mb-1">{t('externalLink.modal.expiry')}</label>
          <select
            value={expiresInDays}
            onChange={(e) => setExpiresInDays(Number(e.target.value))}
            className="w-full rounded-lg border border-outline-variant bg-surface-container px-3 py-2 text-sm text-on-surface focus:outline-none focus:ring-1 focus:ring-primary"
          >
            <option value={7}>{t('externalLink.modal.days7')}</option>
            <option value={14}>{t('externalLink.modal.days14')}</option>
            <option value={30}>{t('externalLink.modal.days30')}</option>
          </select>
        </div>
      </div>

      <div className="flex gap-3 mt-4">
        <Button
          variant="primary"
          onClick={() =>
            onSubmit({
              expires_in_days: expiresInDays,
              client_email: clientEmail || undefined,
              client_name: clientName || undefined,
            })
          }
          disabled={isPending}
        >
          {isPending ? t('externalLink.modal.submitting') : t('externalLink.modal.submit')}
        </Button>
        <Button variant="outline" onClick={onClose} disabled={isPending}>
          {t('externalLink.modal.cancel')}
        </Button>
      </div>
    </Modal>
  );
}

function GeneratedLinkModal({
  url,
  copied,
  onCopy,
  onClose,
  t,
}: {
  url: string;
  copied: boolean;
  onCopy: () => void;
  onClose: () => void;
  t: ApprovalT;
}) {
  return (
    <Modal onClose={onClose}>
      <h3 className="text-base font-semibold text-on-surface mb-2">{t('externalLink.created.title')}</h3>
      <p className="text-xs text-amber-400 mb-4">{t('externalLink.created.warning')}</p>
      <div className="rounded-lg border border-outline-variant bg-surface-container px-3 py-2 text-xs text-on-surface break-all mb-4">
        {url}
      </div>
      <div className="flex gap-3">
        <Button variant="primary" onClick={onCopy}>
          {copied ? t('externalLink.created.copied') : t('externalLink.created.copy')}
        </Button>
        <Button variant="outline" onClick={onClose}>
          {t('externalLink.created.close')}
        </Button>
      </div>
    </Modal>
  );
}

function Modal({ children, onClose }: { children: React.ReactNode; onClose: () => void }) {
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4"
      onClick={onClose}
    >
      <div
        className="w-full max-w-md rounded-2xl border border-outline-variant bg-surface-container-low p-6"
        onClick={(e) => e.stopPropagation()}
      >
        {children}
      </div>
    </div>
  );
}
