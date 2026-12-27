import { useEffect, useMemo, useState } from 'react';
import { useNavigate, useSearch } from '@tanstack/react-router';
import { useTranslation } from 'react-i18next';
import { useConnectedAccounts } from '@services/integrations/hooks/use-connected-accounts';
import { useDisconnectAccount } from '@services/integrations/hooks/use-disconnect-account';
import { integrationsService } from '@services/integrations';
import type { ConnectedAccount, SocialPlatform } from '@services/integrations/types';
import { PLATFORM_META } from './schema';

interface SearchParams {
  connected?: SocialPlatform;
  error?: string;
  reason?: string;
}

export function useWorkspaceIntegrationsPageModel(workspaceId: string) {
  const { t } = useTranslation('integrations');
  const search = useSearch({ from: '/_authenticated/workspaces/$workspaceId/integrations' }) as SearchParams;
  const navigate = useNavigate();
  const { accounts, isLoading } = useConnectedAccounts(workspaceId);
  const { disconnect, isPending: isDisconnecting } = useDisconnectAccount(workspaceId);

  const [connectingPlatform, setConnectingPlatform] = useState<SocialPlatform | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [planningBanner, setPlanningBanner] = useState(false);

  useEffect(() => {
    if (search.error) {
      setErrorMessage(search.error);
      navigate({ to: '/workspaces/$workspaceId/integrations', params: { workspaceId }, search: {}, replace: true });
    } else if (search.connected) {
      setSuccessMessage(t('toasts.connected', { platform: t(`platforms.${search.connected}`) }));
      setPlanningBanner(false);
      navigate({ to: '/workspaces/$workspaceId/integrations', params: { workspaceId }, search: {}, replace: true });
    } else if (search.reason === 'planning') {
      setPlanningBanner(true);
      navigate({ to: '/workspaces/$workspaceId/integrations', params: { workspaceId }, search: {}, replace: true });
    }
  }, [search.error, search.connected, search.reason, navigate, workspaceId, t]);

  const accountsByPlatform = useMemo(() => {
    const map = new Map<SocialPlatform, ConnectedAccount>();
    for (const a of accounts) map.set(a.platform, a);
    return map;
  }, [accounts]);

  const onConnect = async (platform: SocialPlatform) => {
    setErrorMessage(null);
    setSuccessMessage(null);
    setConnectingPlatform(platform);
    try {
      const url = await integrationsService.fetchConnectUrl(workspaceId, platform);
      window.location.assign(url);
    } catch {
      setErrorMessage(t('errors.startFailed'));
      setConnectingPlatform(null);
    }
  };

  const onDisconnect = async (platform: SocialPlatform) => {
    setErrorMessage(null);
    setSuccessMessage(null);
    try {
      await disconnect(platform);
      setSuccessMessage(t('toasts.disconnected', { platform: t(`platforms.${platform}`) }));
    } catch {
      setErrorMessage(t('errors.disconnectFailed'));
    }
  };

  const onBackClick = () => navigate({ to: '/workspaces/$workspaceId', params: { workspaceId } });

  return {
    workspaceId,
    isLoading,
    isDisconnecting,
    connectingPlatform,
    errorMessage,
    successMessage,
    planningBanner,
    platforms: PLATFORM_META,
    accountsByPlatform,
    onConnect,
    onDisconnect,
    onBackClick,
  };
}

export type WorkspaceIntegrationsPageModel = ReturnType<typeof useWorkspaceIntegrationsPageModel>;
