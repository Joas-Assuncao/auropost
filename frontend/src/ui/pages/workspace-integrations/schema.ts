import type { SocialPlatform } from '@services/integrations/types';

export type DisplayPlatform = SocialPlatform | 'tiktok';

export interface PlatformMeta {
  platform: DisplayPlatform;
  icon: string;
  brandColor: string;
  comingSoon?: boolean;
}

export const PLATFORM_META: readonly PlatformMeta[] = [
  { platform: 'instagram', icon: 'photo_camera', brandColor: '#E4405F' },
  { platform: 'linkedin', icon: 'work', brandColor: '#0A66C2' },
  { platform: 'facebook', icon: 'thumb_up', brandColor: '#1877F2', comingSoon: true },
  { platform: 'twitter', icon: 'tag', brandColor: '#000000', comingSoon: true },
  { platform: 'tiktok', icon: 'music_note', brandColor: '#000000', comingSoon: true },
] as const;
