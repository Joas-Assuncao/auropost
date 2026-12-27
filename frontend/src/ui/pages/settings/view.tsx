import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { Button } from '@components/button';
import { Input } from '@components/input';
import type { SettingsPageModel } from './model';

type SettingsViewProps = SettingsPageModel;

export function SettingsView({
  organization,
  orgLoading,
  members,
  membersLoading,
  invites,
  invitesLoading,
  form,
  onInviteSubmit,
  invitePending,
  inviteSuccess,
  inviteError,
  revokeError,
  revokePending,
  onRevokeInvite,
}: SettingsViewProps) {
  const { t } = useTranslation('settings');
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const {
    register,
    formState: { errors },
  } = form;

  return (
    <div className="min-h-screen bg-surface-container-lowest">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <TopBar hasUnreadNotifications={false} onMenuClick={() => setSidebarOpen(true)} />

      <main
        className="lg:ml-64 mt-16 p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-4rem)] overflow-y-auto"
        id="main-content"
        role="main"
      >
        <section className="mb-6 sm:mb-8" aria-label="Page header">
          <h2 className="text-2xl sm:text-3xl font-headline italic text-on-surface">
            {t('title')}
          </h2>
        </section>

        <div className="max-w-3xl space-y-6">
          {/* Organization card */}
          <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
            <h3 className="text-base font-semibold text-on-surface mb-4">
              {t('organization.title')}
            </h3>
            {orgLoading ? (
              <div role="status" className="flex items-center gap-3 text-sm text-on-surface-variant">
                <div className="h-4 w-4 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
              </div>
            ) : (
              <div className="space-y-1">
                <p className="text-xs text-on-surface-variant uppercase tracking-wider">
                  {t('organization.name')}
                </p>
                <p className="text-sm text-on-surface font-medium">{organization?.name ?? '—'}</p>
              </div>
            )}
          </div>

          {/* Members card */}
          <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
            <h3 className="text-base font-semibold text-on-surface mb-4">{t('members.title')}</h3>
            {membersLoading ? (
              <div role="status" className="flex items-center gap-3 text-sm text-on-surface-variant">
                <div className="h-4 w-4 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
                <span>{t('members.loading')}</span>
              </div>
            ) : members.length === 0 ? (
              <p className="text-sm text-on-surface-variant">{t('members.empty')}</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-left border-b border-outline-variant">
                      <th className="pb-2 pr-4 text-xs text-on-surface-variant font-medium uppercase tracking-wider">
                        {t('members.columns.name')}
                      </th>
                      <th className="pb-2 pr-4 text-xs text-on-surface-variant font-medium uppercase tracking-wider">
                        {t('members.columns.email')}
                      </th>
                      <th className="pb-2 text-xs text-on-surface-variant font-medium uppercase tracking-wider">
                        {t('members.columns.role')}
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800">
                    {members.map((member) => (
                      <tr key={member.id}>
                        <td className="py-3 pr-4 text-on-surface">{member.user_name || '—'}</td>
                        <td className="py-3 pr-4 text-on-surface-variant">{member.user_email}</td>
                        <td className="py-3">
                          <span className="inline-block px-2 py-0.5 rounded-full text-xs font-medium bg-primary/10 text-primary">
                            {member.role}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Pending invites card */}
          <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
            <h3 className="text-base font-semibold text-on-surface mb-4">{t('invites.title')}</h3>
            {revokeError && (
              <div role="alert" className="mb-4 rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400">
                {revokeError}
              </div>
            )}
            {invitesLoading ? (
              <div role="status" className="flex items-center gap-3 text-sm text-on-surface-variant">
                <div className="h-4 w-4 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
                <span>{t('invites.loading')}</span>
              </div>
            ) : invites.length === 0 ? (
              <p className="text-sm text-on-surface-variant">{t('invites.empty')}</p>
            ) : (
              <div className="space-y-2">
                {invites.map((invite) => (
                  <div
                    key={invite.id}
                    className="flex items-center justify-between gap-4 py-3 border-b border-outline-variant last:border-0"
                  >
                    <div className="min-w-0">
                      <p className="text-sm text-on-surface truncate">{invite.email}</p>
                      <p className="text-xs text-on-surface-variant">
                        {t('invites.columns.role')}: {invite.role} ·{' '}
                        {t('invites.columns.expiresAt')}:{' '}
                        {new Date(invite.expires_at).toLocaleDateString()}
                      </p>
                    </div>
                    <Button
                      type="button"
                      variant="destructive"
                      size="sm"
                      disabled={revokePending}
                      onClick={() => onRevokeInvite(invite.id)}
                    >
                      {revokePending ? t('invites.revoking') : t('invites.revoke')}
                    </Button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Invite form card */}
          <div className="rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-6">
            <h3 className="text-base font-semibold text-on-surface mb-4">
              {t('inviteForm.title')}
            </h3>
            <form onSubmit={onInviteSubmit} noValidate className="space-y-4">
              {inviteSuccess && (
                <div role="alert" className="rounded-lg border border-green-800 bg-green-950/50 px-4 py-3 text-sm text-green-400">
                  {inviteSuccess}
                </div>
              )}
              {inviteError && (
                <div role="alert" className="rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400">
                  {inviteError}
                </div>
              )}
              <div className="flex gap-3 items-start">
                <div className="flex-1">
                  <Input
                    id="invite-email"
                    type="email"
                    label={t('inviteForm.emailLabel')}
                    placeholder={t('inviteForm.emailPlaceholder')}
                    error={errors.email?.message}
                    disabled={invitePending}
                    {...register('email')}
                  />
                </div>
                <div className="pt-6">
                  <Button
                    type="submit"
                    variant="primary"
                    isLoading={invitePending}
                    disabled={invitePending}
                  >
                    {invitePending ? t('inviteForm.submitting') : t('inviteForm.submit')}
                  </Button>
                </div>
              </div>
            </form>
          </div>
        </div>
      </main>
    </div>
  );
}
