import { useMemo, useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { useTranslation } from 'react-i18next';
import { useOrganization } from '@services/organization/hooks/use-organization';
import { useOrganizationMembers } from '@services/organization/hooks/use-organization-members';
import { useOrganizationInvites } from '@services/organization/hooks/use-organization-invites';
import { useSendInvite } from '@services/organization/hooks/use-send-invite';
import { useRevokeInvite } from '@services/organization/hooks/use-revoke-invite';
import { inviteFormSchema, type InviteFormData } from './schema';

export function useSettingsPageModel() {
  const { t } = useTranslation('settings');
  const { organization, isLoading: orgLoading } = useOrganization();
  const { members, isLoading: membersLoading } = useOrganizationMembers(organization?.id);
  const { invites, isLoading: invitesLoading } = useOrganizationInvites(organization?.id);
  const sendInvite = useSendInvite(organization?.id ?? '');
  const revokeInvite = useRevokeInvite(organization?.id ?? '');

  const [inviteSuccess, setInviteSuccess] = useState<string | null>(null);
  const [inviteError, setInviteError] = useState<string | null>(null);
  const [revokeError, setRevokeError] = useState<string | null>(null);

  const schema = useMemo(() => inviteFormSchema(t as (key: string) => string), [t]);

  const form = useForm<InviteFormData>({
    resolver: zodResolver(schema),
    defaultValues: { email: '' },
  });

  const onInviteSubmit = form.handleSubmit(async (data) => {
    setInviteSuccess(null);
    setInviteError(null);
    try {
      await sendInvite.mutateAsync(data.email);
      setInviteSuccess(t('inviteForm.success'));
      form.reset();
    } catch (err: unknown) {
      const status = (err as { response?: { status?: number } })?.response?.status;
      if (status === 409) {
        setInviteError(t('inviteForm.errors.alreadyMember'));
      } else {
        setInviteError(t('inviteForm.errors.generic'));
      }
    }
  });

  const onRevokeInvite = async (inviteId: string) => {
    setRevokeError(null);
    try {
      await revokeInvite.mutateAsync(inviteId);
    } catch {
      setRevokeError(t('invites.revokeError'));
    }
  };

  return {
    organization,
    orgLoading,
    members,
    membersLoading,
    invites,
    invitesLoading,
    form,
    onInviteSubmit,
    invitePending: sendInvite.isPending,
    inviteSuccess,
    inviteError,
    revokeError,
    revokePending: revokeInvite.isPending,
    onRevokeInvite,
  };
}

export type SettingsPageModel = ReturnType<typeof useSettingsPageModel>;
