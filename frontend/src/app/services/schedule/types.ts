import type { ContentMedium, ContentType } from '@services/content/types';

export type SchedulePlatform = 'instagram' | 'facebook' | 'linkedin' | 'twitter' | 'tiktok';

export type ScheduleStatus =
  | 'pending_approval'
  | 'scheduled'
  | 'publishing'
  | 'published'
  | 'failed'
  | 'canceled';

export const SCHEDULE_PLATFORMS: SchedulePlatform[] = [
  'instagram',
  'facebook',
  'linkedin',
  'twitter',
  'tiktok',
];

export interface Schedule {
  id: string;
  content_id: string;
  platform: string;
  scheduled_at: string | null;
  published_at: string | null;
  status: ScheduleStatus;
}

export interface ScheduleListItem {
  id: string;
  content_id: string;
  content_title: string;
  caption_preview: string;
  thumbnail_url: string | null;
  platform: string;
  scheduled_at: string | null;
  published_at: string | null;
  status: ScheduleStatus;
  content_type?: ContentType;
  medium?: ContentMedium;
}

export interface ScheduleListResponse {
  items: ScheduleListItem[];
}

export interface ScheduleDetail {
  id: string;
  content_id: string;
  workspace_id: string;
  content_title: string;
  content_caption: string;
  content_status: string;
  thumbnail_url: string | null;
  platform: string;
  scheduled_at: string | null;
  published_at: string | null;
  status: ScheduleStatus;
  content_type?: ContentType;
  medium?: ContentMedium;
}

export interface CreateScheduleRequest {
  content_id: string;
  platform: string;
  scheduled_at: string;
}

export interface UpdateScheduleRequest {
  platform?: string;
  scheduled_at?: string;
}
