import { useTranslation } from 'react-i18next';
import { useTheme } from '@app/contexts/theme/use-theme';

export function ThemeSwitcher() {
  const { t } = useTranslation('common');
  const { theme, toggleTheme } = useTheme();
  const isDark = theme === 'dark';
  const label = isDark ? t('theme.toggleToLight') : t('theme.toggleToDark');

  return (
    <button
      type="button"
      onClick={toggleTheme}
      className="text-on-surface-variant hover:text-on-surface transition-colors p-1 rounded"
      aria-label={label}
      title={label}
    >
      <span className="material-symbols-outlined text-xl" aria-hidden="true">
        {isDark ? 'light_mode' : 'dark_mode'}
      </span>
    </button>
  );
}
