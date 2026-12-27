import { Link, useNavigate, useRouterState } from '@tanstack/react-router';
import { useTranslation } from 'react-i18next';
import { cn } from '@lib/cn';
import type { Workspace } from '@services/workspace/types';

const STATIC_NAV_ITEMS = [
  { key: 'dashboard' as const, icon: 'dashboard', href: '/dashboard', disabled: false },
  { key: 'workspaces' as const, icon: 'workspaces', href: '/workspaces', disabled: false },
  { key: 'ideasBank' as const, icon: 'lightbulb', href: '/idea-bank', disabled: false },
] as const;

const WORKSPACE_SCOPED_ITEMS = [
  { key: 'contents' as const, icon: 'article', segment: 'contents' },
  { key: 'planning' as const, icon: 'edit_calendar', segment: 'planning' },
  { key: 'schedules' as const, icon: 'event', segment: 'schedules' },
  { key: 'calendar' as const, icon: 'calendar_today', segment: 'calendar' },
  { key: 'channels' as const, icon: 'share', segment: 'integrations' },
  { key: 'performance' as const, icon: 'trending_up', segment: 'performance' },
] as const;

const COMING_SOON_ITEMS = [
  { key: 'team' as const, icon: 'group' },
] as const;

const BOTTOM_NAV_ITEMS = [
  { key: 'settings' as const, icon: 'settings', href: '/settings', disabled: false },
  { key: 'billing' as const, icon: 'credit_card', href: '/billing', disabled: false },
] as const;

interface SidebarViewProps {
  userName: string;
  userEmail: string;
  userInitials: string;
  logoUrl: string | null;
  isOpen: boolean;
  onClose: () => void;
  workspaces: Workspace[];
  selectedWorkspaceId: string | null;
  onSelectWorkspace: (id: string) => void;
  workspacesLoading: boolean;
  onLogout: () => void;
  isLoggingOut: boolean;
}

export function SidebarView({
  userName,
  userEmail,
  userInitials,
  logoUrl,
  isOpen,
  onClose,
  workspaces,
  selectedWorkspaceId,
  onSelectWorkspace,
  workspacesLoading,
  onLogout,
  isLoggingOut,
}: SidebarViewProps) {
  const { t } = useTranslation('dashboard');
  const { t: tWorkspaces } = useTranslation('workspaces');
  const { t: tCommon } = useTranslation('common');
  const navigate = useNavigate();
  const currentPath = useRouterState({ select: (s) => s.location.pathname });

  const isStaticActive = (href: string) => currentPath === href;

  const isWorkspaceScopedActive = (segment: string) =>
    currentPath.includes(`/${segment}`);

  const handleWorkspaceScopedClick = (segment: string) => {
    if (!selectedWorkspaceId) return;
    navigate({ to: `/workspaces/${selectedWorkspaceId}/${segment}` as never });
    onClose();
  };

  return (
    <>
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/60 z-40 lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      )}

      <aside
        className={cn(
          'h-screen w-64 fixed left-0 top-0 bg-surface-container-low/60 backdrop-blur-xl border-r border-outline-variant/30 flex flex-col py-8 px-4 z-50 transition-transform duration-300',
          'lg:translate-x-0',
          isOpen ? 'translate-x-0' : '-translate-x-full',
        )}
        aria-label={t('nav.dashboard')}
      >
        {/* Close button — mobile only */}
        <button
          className="absolute top-4 right-4 lg:hidden text-on-surface-variant hover:text-white transition-colors"
          onClick={onClose}
          aria-label="Fechar menu"
        >
          <span className="material-symbols-outlined text-2xl">close</span>
        </button>

        <div className="mb-12 px-4">
          <img src="/Logotype.svg" alt="Auropost" className="h-8 w-auto" />
          <p className="text-[0.6875rem] uppercase font-bold tracking-wider text-on-surface-variant mt-2">
            AI Marketing Agency
          </p>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto" role="navigation">
          {/* Static items */}
          {STATIC_NAV_ITEMS.map((item) => {
            const isActive = isStaticActive(item.href);
            return (
              <Link
                key={item.key}
                to={item.href}
                onClick={onClose}
                aria-current={isActive ? 'page' : undefined}
                data-tour-id={`nav-${item.key}`}
                className={cn(
                  'flex items-center gap-3 px-4 py-3 rounded-lg transition-colors duration-300 text-sm',
                  isActive
                    ? 'border-r-2 border-primary-container text-primary font-bold bg-surface-container-high/30'
                    : 'hover:bg-surface-container-high/50 text-on-surface-variant font-medium',
                )}
              >
                <span className="material-symbols-outlined text-xl" aria-hidden="true">
                  {item.icon}
                </span>
                <span>{t(`nav.${item.key}`)}</span>
              </Link>
            );
          })}

          {/* Workspace-scoped items */}
          {WORKSPACE_SCOPED_ITEMS.map((item) => {
            const isActive = isWorkspaceScopedActive(item.segment);
            const disabled = !selectedWorkspaceId;
            return (
              <button
                key={item.key}
                onClick={() => handleWorkspaceScopedClick(item.segment)}
                disabled={disabled}
                aria-current={isActive ? 'page' : undefined}
                data-tour-id={`nav-${item.key}`}
                className={cn(
                  'w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-colors duration-300 text-sm',
                  disabled
                    ? 'text-on-surface-variant opacity-50 cursor-not-allowed'
                    : isActive
                      ? 'border-r-2 border-primary-container text-primary font-bold bg-surface-container-high/30'
                      : 'hover:bg-surface-container-high/50 text-on-surface-variant font-medium cursor-pointer',
                )}
              >
                <span className="material-symbols-outlined text-xl" aria-hidden="true">
                  {item.icon}
                </span>
                <span>{t(`nav.${item.key}`)}</span>
              </button>
            );
          })}

          {/* Coming soon items */}
          {COMING_SOON_ITEMS.map((item) => (
            <div
              key={item.key}
              aria-disabled="true"
              title={t('nav.comingSoon')}
              className="flex items-center gap-3 px-4 py-3 rounded-lg text-sm text-on-surface-variant font-medium cursor-not-allowed opacity-50"
            >
              <span className="material-symbols-outlined text-xl" aria-hidden="true">
                {item.icon}
              </span>
              <span className="flex-1">{t(`nav.${item.key}`)}</span>
              <span className="text-[0.625rem] uppercase tracking-wider text-on-surface-variant font-bold">
                {t('nav.comingSoonBadge')}
              </span>
            </div>
          ))}

          {/* Settings + Billing — always last */}
          {BOTTOM_NAV_ITEMS.map((item) => {
            const isActive = isStaticActive(item.href);
            return (
              <Link
                key={item.key}
                to={item.href}
                onClick={onClose}
                aria-current={isActive ? 'page' : undefined}
                data-tour-id={`nav-${item.key}`}
                className={cn(
                  'flex items-center gap-3 px-4 py-3 rounded-lg transition-colors duration-300 text-sm',
                  isActive
                    ? 'border-r-2 border-primary-container text-primary font-bold bg-surface-container-high/30'
                    : 'hover:bg-surface-container-high/50 text-on-surface-variant font-medium',
                )}
              >
                <span className="material-symbols-outlined text-xl" aria-hidden="true">
                  {item.icon}
                </span>
                <span>{t(`nav.${item.key}`)}</span>
              </Link>
            );
          })}
        </nav>

        {/* Workspace selector */}
        <div className="mt-4 px-1 mb-3" data-tour-id="workspace-selector">
          <p className="text-[0.625rem] uppercase tracking-wider text-on-surface-variant font-bold mb-1.5 px-1">
            {tWorkspaces('selector.label')}
          </p>
          {workspacesLoading ? (
            <div className="flex items-center gap-2 px-3 py-2 text-xs text-on-surface-variant">
              <div className="h-3 w-3 animate-spin rounded-full border border-outline-variant border-t-primary" />
              <span>...</span>
            </div>
          ) : workspaces.length === 0 ? (
            <Link
              to="/workspaces"
              onClick={onClose}
              className="block text-xs text-primary hover:underline px-3 py-2"
            >
              {tWorkspaces('selector.empty')}
            </Link>
          ) : (
            <select
              value={selectedWorkspaceId ?? ''}
              onChange={(e) => onSelectWorkspace(e.target.value)}
              className="w-full rounded-lg bg-surface-container-high/80 border border-outline-variant text-on-surface text-sm px-3 py-2 focus:outline-none focus:ring-1 focus:ring-primary cursor-pointer"
            >
              {!selectedWorkspaceId && (
                <option value="" disabled>
                  {tWorkspaces('selector.placeholder')}
                </option>
              )}
              {workspaces.map((ws) => (
                <option key={ws.id} value={ws.id}>
                  {ws.name}
                </option>
              ))}
            </select>
          )}
        </div>

        {/* User info + logout */}
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => { navigate({ to: '/brand-profile' as never }); onClose(); }}
            data-tour-id="brand-profile"
            className="flex-1 min-w-0 px-4 py-4 rounded-xl bg-surface-container backdrop-blur-xl flex items-center gap-3 hover:bg-surface-container-high transition-colors text-left group"
          >
            <div className="w-10 h-10 rounded-full bg-primary-container flex items-center justify-center text-white font-bold text-sm shrink-0 overflow-hidden">
              {logoUrl
                ? <img src={logoUrl} alt={userName} className="w-full h-full object-cover" />
                : userInitials
              }
            </div>
            <div className="overflow-hidden flex-1 min-w-0">
              <p className="text-sm font-bold text-on-surface truncate">{userName}</p>
              <p className="text-xs text-on-surface-variant truncate">{userEmail}</p>
            </div>
          </button>
          <button
            type="button"
            onClick={onLogout}
            disabled={isLoggingOut}
            title={tCommon('actions.signOut')}
            className="shrink-0 w-10 h-10 rounded-xl bg-surface-container backdrop-blur-xl flex items-center justify-center text-on-surface-variant hover:bg-surface-container-high hover:text-error transition-colors disabled:opacity-50"
          >
            <span className="material-symbols-outlined text-xl">logout</span>
          </button>
        </div>
      </aside>
    </>
  );
}
