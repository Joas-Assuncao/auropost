import { useTranslation } from 'react-i18next';
import { LanguageSwitcher } from '@components/language-switcher';
import { ThemeSwitcher } from '@components/theme-switcher';

interface TopBarViewProps {
  onNotificationsClick: () => void;
  hasUnreadNotifications: boolean;
  onMenuClick: () => void;
  onTourClick: () => void;
}

export function TopBarView({ onNotificationsClick, hasUnreadNotifications, onMenuClick, onTourClick }: TopBarViewProps) {
  const { t } = useTranslation('dashboard');

  return (
    <header
      className="fixed top-0 left-0 right-0 lg:left-64 h-16 bg-background/40 backdrop-blur-md z-40 flex justify-end items-center px-4 sm:px-6 lg:px-8 border-b border-outline-variant/30"
      role="banner"
      data-tour-id="topbar"
    >
      {/* Hamburger — mobile only */}
      <button
        className="lg:hidden text-on-surface-variant hover:text-on-surface transition-colors shrink-0 mr-3"
        onClick={onMenuClick}
        aria-label="Abrir menu"
      >
        <span className="material-symbols-outlined text-2xl">menu</span>
      </button>

      {/* 
      <div className="hidden md:flex items-center flex-1 max-w-md">
        <div className="relative w-full">
          <span
            className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant text-lg pointer-events-none"
            aria-hidden="true"
          >
            search
          </span>
          <input
            className="w-full bg-surface-container-low border-none rounded-full py-2 pl-10 pr-4 text-sm focus:ring-1 focus:ring-primary-container placeholder:text-on-surface-variant text-on-surface focus:outline-none transition-all"
            placeholder={t('topBar.searchPlaceholder')}
            type="text"
            aria-label={t('topBar.searchPlaceholder')}
          />
        </div>
      </div> */}

      {/* Spacer on mobile so actions stay right-aligned */}
      <div className="flex-1 lg:hidden" />

      <div className="flex items-center gap-3 sm:gap-6">
        <button
          className="relative text-on-surface-variant hover:text-on-surface transition-colors"
          onClick={onTourClick}
          aria-label={t('topBar.openTour')}
          data-tour-id="tour-trigger"
        >
          <span className="material-symbols-outlined text-xl" aria-hidden="true">
            help_outline
          </span>
        </button>

        <button
          className="relative text-on-surface-variant hover:text-on-surface transition-colors"
          onClick={onNotificationsClick}
          aria-label={t('topBar.notifications')}
        >
          <span className="material-symbols-outlined text-xl" aria-hidden="true">
            notifications
          </span>
          {hasUnreadNotifications && (
            <span
              className="absolute top-0 right-0 w-2 h-2 bg-primary rounded-full border-2 border-background"
              aria-hidden="true"
            />
          )}
        </button>

        <div className="hidden sm:block h-8 w-px bg-outline-variant/40" aria-hidden="true" />
{/* 
        <div className="hidden sm:flex items-center gap-3">
          <span className="text-xs font-bold text-on-surface-variant uppercase tracking-widest">
            {t('topBar.premiumPlan')}
          </span>
        </div>

        <div className="hidden sm:block h-8 w-px bg-outline-variant/40" aria-hidden="true" />
 */}
        <ThemeSwitcher />

        <div className="hidden sm:block h-8 w-px bg-outline-variant/40" aria-hidden="true" />

        <LanguageSwitcher />
      </div>
    </header>
  );
}
