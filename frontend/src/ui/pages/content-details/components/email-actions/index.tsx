import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '@components/button';
import { copyHtml, copyText } from '@lib/clipboard';

type ActionKey = 'formatted' | 'html' | 'subject' | 'plainText';

const ICONS: Record<ActionKey, string> = {
  formatted: 'content_paste',
  html: 'code',
  subject: 'subject',
  plainText: 'notes',
};

interface EmailActionsProps {
  html: string;
  subject: string;
  plainText: string;
}

export function EmailActions({ html, subject, plainText }: EmailActionsProps) {
  const { t } = useTranslation('content');
  const [copied, setCopied] = useState<ActionKey | null>(null);
  const [failed, setFailed] = useState(false);

  const run = async (key: ActionKey, action: () => Promise<void>) => {
    setFailed(false);
    try {
      await action();
      setCopied(key);
      window.setTimeout(() => setCopied(null), 2000);
    } catch {
      setFailed(true);
    }
  };

  const actions: { key: ActionKey; onClick: () => void; disabled?: boolean }[] = [
    {
      key: 'formatted',
      onClick: () => run('formatted', () => copyHtml(html, plainText)),
    },
    {
      key: 'html',
      onClick: () => run('html', () => copyText(html)),
    },
    {
      key: 'subject',
      onClick: () => run('subject', () => copyText(subject)),
      disabled: !subject,
    },
    {
      key: 'plainText',
      onClick: () => run('plainText', () => copyText(plainText)),
      disabled: !plainText,
    },
  ];

  return (
    <div className="space-y-3">
      {failed && (
        <div
          role="alert"
          className="rounded-lg border border-red-800 bg-red-950/50 px-3 py-2 text-xs text-red-400"
        >
          {t('details.emailActions.error')}
        </div>
      )}

      <ul className="space-y-2">
        {actions.map(({ key, onClick, disabled }) => (
          <li
            key={key}
            className="flex items-center justify-between gap-3 rounded-lg border border-outline-variant bg-surface-container px-3 py-2.5"
          >
            <div className="min-w-0">
              <p className="text-sm font-medium text-on-surface">
                {t(`details.emailActions.${key}.label`)}
              </p>
              <p className="text-xs text-on-surface-variant">
                {t(`details.emailActions.${key}.hint`)}
              </p>
            </div>
            <Button
              variant="outline"
              onClick={onClick}
              disabled={disabled}
              className="shrink-0 flex items-center gap-1.5"
            >
              <span className="material-symbols-outlined text-base leading-none" aria-hidden="true">
                {copied === key ? 'check' : ICONS[key]}
              </span>
              {copied === key ? t('details.emailActions.copied') : t('details.emailActions.copy')}
            </Button>
          </li>
        ))}
      </ul>
    </div>
  );
}
