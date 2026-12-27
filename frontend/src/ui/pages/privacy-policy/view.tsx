import { useTranslation } from 'react-i18next';

type T = (key: string, options?: Record<string, unknown>) => string;

const SECTIONS = [
  'controller',
  'dataCollected',
  'socialIntegrations',
  'aiContent',
  'payments',
  'purposes',
  'thirdParties',
  'retention',
  'rights',
  'security',
  'cookies',
  'transfers',
  'minors',
  'changes',
  'contact',
] as const;

export function PrivacyPolicyView() {
  const { t: rawT } = useTranslation('legal');
  const t = rawT as unknown as T;

  return (
    <div className="min-h-screen bg-surface-container-lowest text-on-surface">
      <div className="max-w-3xl mx-auto px-6 py-12 space-y-10">
        <header className="space-y-2">
          <span className="text-2xl font-headline italic text-primary">Auropost</span>
          <h1 className="text-3xl font-bold text-on-surface">{t('title')}</h1>
          <p className="text-sm text-on-surface-variant">{t('lastUpdated')}</p>
          <p className="text-base text-on-surface-variant leading-relaxed pt-2">{t('intro')}</p>
        </header>

        {SECTIONS.map((key) => (
          <Section key={key} sectionKey={key} t={t} />
        ))}

        <footer className="pt-6 border-t border-outline-variant text-xs text-on-surface-variant">
          © {new Date().getFullYear()} Auropost. {t('title')}.
        </footer>
      </div>
    </div>
  );
}

function Section({ sectionKey, t }: { sectionKey: string; t: T }) {
  const title = t(`${sectionKey}.title`);
  const body = t(`${sectionKey}.body`, { defaultValue: '' });
  const intro = t(`${sectionKey}.intro`, { defaultValue: '' });
  const declaration = t(`${sectionKey}.declaration`, { defaultValue: '' });
  const deletion = t(`${sectionKey}.deletion`, { defaultValue: '' });
  const footer = t(`${sectionKey}.footer`, { defaultValue: '' });
  const contactEmail = t(`${sectionKey}.email`, { defaultValue: '' });
  const contactBody = t(`${sectionKey}.contact`, { defaultValue: '' });

  const rawItems = t(`${sectionKey}.items`, { returnObjects: true, defaultValue: '[]' });
  const items: string[] = Array.isArray(rawItems) ? rawItems : [];

  return (
    <section className="space-y-3">
      <h2 className="text-xl font-semibold text-on-surface">{title}</h2>

      {intro && <p className="text-base text-on-surface-variant leading-relaxed">{intro}</p>}
      {body && <p className="text-base text-on-surface-variant leading-relaxed">{body}</p>}

      {items.length > 0 && (
        <ul className="list-disc list-inside space-y-1 pl-2">
          {items.map((item, i) => (
            <li key={i} className="text-base text-on-surface-variant leading-relaxed">
              {item}
            </li>
          ))}
        </ul>
      )}

      {declaration && (
        <p className="text-base text-on-surface-variant leading-relaxed italic border-l-2 border-primary pl-4">
          {declaration}
        </p>
      )}
      {deletion && <p className="text-base text-on-surface-variant leading-relaxed">{deletion}</p>}
      {footer && <p className="text-sm text-on-surface-variant leading-relaxed font-medium">{footer}</p>}
      {contactBody && <p className="text-base text-on-surface-variant leading-relaxed">{contactBody}</p>}
      {contactEmail && (
        <a
          href={`mailto:${contactEmail}`}
          className="inline-block text-primary hover:underline text-base"
        >
          {contactEmail}
        </a>
      )}
    </section>
  );
}
