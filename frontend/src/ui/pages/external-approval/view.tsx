import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '@components/button';
import { ContentCover } from '@components/content-cover';
import type { ExternalApprovalPageModel } from './model';

type Props = ExternalApprovalPageModel;

function formatDate(value: string | null): string {
  if (!value) return '—';
  return new Date(value).toLocaleString();
}

export function ExternalApprovalView({ linkState, preview, decision, isSubmitting, onDecide }: Props) {
  const { t } = useTranslation('approval');

  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [note, setNote] = useState('');

  const canSubmit = name.trim().length > 0 && email.trim().length > 0;

  if (linkState === 'loading') {
    return (
      <PortalShell>
        <p className="text-on-surface-variant text-sm">{t('portal.loading')}</p>
      </PortalShell>
    );
  }

  if (linkState === 'invalid') {
    return (
      <PortalShell>
        <StatusCard message={t('portal.invalid')} />
      </PortalShell>
    );
  }

  if (linkState === 'expired') {
    return (
      <PortalShell>
        <StatusCard message={t('portal.expired')} />
      </PortalShell>
    );
  }

  if (linkState === 'used') {
    return (
      <PortalShell>
        <StatusCard message={t('portal.used')} />
      </PortalShell>
    );
  }

  if (linkState === 'decided' && decision) {
    const msg = decision === 'approve' ? t('portal.success.approved') : t('portal.success.rejected');
    return (
      <PortalShell>
        <StatusCard message={msg} sub={t('portal.success.message') as string} />
      </PortalShell>
    );
  }

  return (
    <PortalShell>
      <div className="space-y-6">
        <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-4">
          <h2 className="text-base font-semibold text-on-surface">{t('portal.preview')}</h2>

          <div className="flex gap-3 text-sm text-on-surface">
            <span className="text-on-surface-variant">{t('portal.platform')}:</span>
            <span className="capitalize">{preview?.platform}</span>
          </div>
          <div className="flex gap-3 text-sm text-on-surface">
            <span className="text-on-surface-variant">{t('portal.scheduledAt')}:</span>
            <span>{formatDate(preview?.scheduled_at ?? null)}</span>
          </div>

          {preview && (
            <ContentCover
              imageUrl={preview.thumbnail_url}
              contentType={preview.content_type}
              medium={preview.medium}
              title={preview.content_title}
              excerpt={preview.content_caption}
              size="lg"
              className="w-full max-w-md aspect-4/3 rounded-xl"
            />
          )}

          {preview?.content_caption && (
            <div>
              <p className="text-xs text-on-surface-variant mb-1">{t('portal.caption')}</p>
              <p className="text-sm text-on-surface whitespace-pre-wrap leading-relaxed">
                {preview.content_caption}
              </p>
            </div>
          )}
        </div>

        <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6 space-y-4">
          <h2 className="text-base font-semibold text-on-surface">{t('portal.decide.title')}</h2>

          <div>
            <label className="block text-xs text-on-surface-variant mb-1">{t('portal.decide.name')}</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder={t('portal.decide.namePlaceholder')}
              className="w-full rounded-lg border border-outline-variant bg-surface-container px-3 py-2 text-sm text-on-surface placeholder-slate-600 focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </div>

          <div>
            <label className="block text-xs text-on-surface-variant mb-1">{t('portal.decide.email')}</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder={t('portal.decide.emailPlaceholder')}
              className="w-full rounded-lg border border-outline-variant bg-surface-container px-3 py-2 text-sm text-on-surface placeholder-slate-600 focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </div>

          <div>
            <label className="block text-xs text-on-surface-variant mb-1">{t('portal.decide.note')}</label>
            <textarea
              value={note}
              onChange={(e) => setNote(e.target.value)}
              placeholder={t('portal.decide.notePlaceholder')}
              rows={3}
              className="w-full rounded-lg border border-outline-variant bg-surface-container px-3 py-2 text-sm text-on-surface placeholder-slate-600 focus:outline-none focus:ring-1 focus:ring-primary resize-none"
            />
          </div>

          <div className="flex gap-3">
            <Button
              variant="primary"
              onClick={() => onDecide({ decision: 'approve', name, email, note: note || undefined })}
              disabled={!canSubmit || isSubmitting}
            >
              {isSubmitting ? t('portal.decide.submitting') : t('portal.decide.approve')}
            </Button>
            <Button
              variant="outline"
              onClick={() => onDecide({ decision: 'reject', name, email, note: note || undefined })}
              disabled={!canSubmit || isSubmitting}
            >
              {t('portal.decide.reject')}
            </Button>
          </div>
        </div>
      </div>
    </PortalShell>
  );
}

function PortalShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-surface-container-lowest flex flex-col items-center py-12 px-4">
      <div className="w-full max-w-2xl space-y-6">
        <div className="flex items-center gap-2 mb-4">
          <span className="text-xl font-headline italic text-primary">Auropost</span>
        </div>
        {children}
      </div>
    </div>
  );
}

function StatusCard({ message, sub }: { message: string; sub?: string }) {
  return (
    <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-8 text-center space-y-2">
      <p className="text-on-surface font-semibold">{message}</p>
      {sub && <p className="text-on-surface-variant text-sm">{sub}</p>}
    </div>
  );
}
