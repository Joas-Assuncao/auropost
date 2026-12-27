export enum SocialPlatform {
  Instagram = "instagram",
  Facebook = "facebook",
  LinkedIn = "linkedin",
  X = "x",
  TikTok = "tiktok",
}

export const ALL_SOCIAL_PLATFORMS = [
  SocialPlatform.Instagram,
  SocialPlatform.Facebook,
  SocialPlatform.LinkedIn,
  SocialPlatform.X,
  SocialPlatform.TikTok,
] as const;

export interface ISocialChannel {
  platform: SocialPlatform;
  username: string | null;
  connected: boolean;
  connected_at: string | null;
}
