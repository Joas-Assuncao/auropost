import { httpClient } from "@services/http-client";

export interface ISocialChannelStatus {
  platform: string;
  connected: boolean;
  username: string | null;
  connected_at: string | null;
}

export interface IChannelsResponse {
  channels: ISocialChannelStatus[];
}

export async function getChannels(): Promise<IChannelsResponse> {
  const { data } = await httpClient.get<IChannelsResponse>("/onboarding/step/4/channels");
  return data;
}

export async function disconnectChannel(platform: string): Promise<void> {
  await httpClient.delete(`/onboarding/step/4/channels/${platform}`);
}

export async function advanceStep4(): Promise<{ workspace_id: string; onboarding_step: number }> {
  const { data } = await httpClient.put<{ workspace_id: string; onboarding_step: number }>(
    "/onboarding/step/4",
  );
  return data;
}

export async function getSocialConnectUrl(
  platform: string,
): Promise<{ platform: string; authorization_url: string }> {
  const { data } = await httpClient.get<{ platform: string; authorization_url: string }>(
    `/social/${platform}/connect`,
  );
  return data;
}
