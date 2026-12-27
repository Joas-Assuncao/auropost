import { useTranslation } from 'react-i18next';

const LANGUAGES = [
  { code: 'en', label: 'EN' },
  { code: 'pt', label: 'PT' },
  { code: 'es', label: 'ES' },
];

export function LanguageSwitcher() {
  const { i18n } = useTranslation();
  const current = (i18n.resolvedLanguage ?? i18n.language ?? 'en').split('-')[0];

  return (
    <div className="flex items-center gap-1" aria-label="Idioma">
      {LANGUAGES.map(({ code, label }) => (
        <button
          key={code}
          onClick={() => i18n.changeLanguage(code)}
          className={`text-xs font-bold uppercase tracking-widest px-1.5 py-0.5 rounded transition-colors ${
            current === code
              ? 'text-primary'
              : 'text-on-surface-variant hover:text-on-surface'
          }`}
          aria-pressed={current === code}
        >
          {label}
        </button>
      ))}
    </div>
  );
}
