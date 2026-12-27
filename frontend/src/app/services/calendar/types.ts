import type { ContentMedium, ContentType } from '@services/content/types';

export interface CalendarItem {
  publication_id: string;
  content_id: string;
  title: string;
  image_url: string | null;
  scheduled_at: string;
  content_type?: ContentType;
  medium?: ContentMedium;
}

export interface CalendarListResponse {
  items: CalendarItem[];
}
