export type SocialPlatform = 'instagram' | 'facebook' | 'linkedin' | 'twitter' | 'tiktok';

export const SOCIAL_PLATFORMS: readonly SocialPlatform[] = [
  'instagram',
  'facebook',
  'linkedin',
  'twitter',
  'tiktok',
] as const;

export interface AccountCapabilities {
  publish: boolean;
  insights: boolean;
}

export interface ConnectedAccount {
  platform: SocialPlatform;
  username: string;
  external_id: string;
  connected_at: string | null;
  token_expires_at: string | null;
  capabilities: AccountCapabilities;
  reconnect_required: boolean;
}
