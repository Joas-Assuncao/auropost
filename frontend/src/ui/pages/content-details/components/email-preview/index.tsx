import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { cn } from '@lib/cn';

const VIEWPORT_WIDTHS: Record<'desktop' | 'mobile', string> = {
  desktop: '100%',
  mobile: '375px',
};

export function EmailPreview({ html }: { html: string }) {
  const { t } = useTranslation('content');
  const [viewport, setViewport] = useState<'desktop' | 'mobile'>('desktop');

  return (
    <div className="space-y-3">
      <div className="flex gap-2">
        {(['desktop', 'mobile'] as const).map((mode) => (
          <button
            key={mode}
            type="button"
            onClick={() => setViewport(mode)}
            className={cn(
              'rounded-full px-3 py-1 text-xs font-medium transition-colors cursor-pointer',
              viewport === mode
                ? 'bg-primary text-on-primary'
                : 'bg-surface-container text-on-surface-variant hover:bg-surface-container-high',
            )}
          >
            {t(`details.emailPreview.${mode}`)}
          </button>
        ))}
      </div>
      <div className="flex justify-center overflow-x-auto rounded-xl border border-outline-variant bg-surface-container p-4">
        <iframe
          title={t('details.emailPreview.title')}
          srcDoc={html}
          sandbox=""
          style={{ width: VIEWPORT_WIDTHS[viewport], height: '600px', border: 'none', background: '#ffffff' }}
          className="rounded-lg"
        />
      </div>
    </div>
  );
}
