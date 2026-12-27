import { httpClient } from '@services/http-client';
import type { ConnectedAccount, SocialPlatform } from './types';

export const integrationsService = {
  list,
  disconnect,
  fetchConnectUrl,
};

async function list(workspaceId: string): Promise<ConnectedAccount[]> {
  const { data } = await httpClient.get<{ accounts: ConnectedAccount[] }>(
    `/workspaces/${workspaceId}/integrations`,
  );
  return data.accounts;
}

async function disconnect(workspaceId: string, platform: SocialPlatform): Promise<boolean> {
  const { data } = await httpClient.delete<{ disconnected: boolean }>(
    `/workspaces/${workspaceId}/integrations/${platform}`,
  );
  return data.disconnected;
}

async function fetchConnectUrl(workspaceId: string, platform: SocialPlatform, returnPath?: string): Promise<string> {
  const { data } = await httpClient.get<{ url: string }>(
    `/workspaces/${workspaceId}/integrations/${platform}/connect`,
    { params: { origin: window.location.origin, ...(returnPath ? { return_path: returnPath } : {}) } },
  );
  return data.url;
}
