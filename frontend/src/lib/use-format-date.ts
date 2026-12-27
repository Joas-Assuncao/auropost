import { useCallback } from 'react';
import { useTranslation } from 'react-i18next';

const localeMap: Record<string, string> = {
  en: 'en-US',
  pt: 'pt-BR',
  es: 'es-ES',
};

export function useFormatDate() {
  const { i18n } = useTranslation();
  const lang = (i18n.resolvedLanguage ?? i18n.language ?? 'en').split('-')[0];
  const locale = localeMap[lang] ?? 'en-US';

  return useCallback(
    (date: Date, options?: Intl.DateTimeFormatOptions) =>
      date.toLocaleDateString(locale, options),
    [locale],
  );
}
