export type ContentStatus = 'generating' | 'draft' | 'failed' | 'review' | 'approved' | 'ready' | 'archived';

export type ContentType = 'single' | 'carousel' | 'blog_article' | 'email_campaign' | 'video_script';

export type ContentMedium = 'visual' | 'textual' | 'hybrid';

export type EmailObjective = 'promotion' | 'newsletter' | 'nurture' | 'reengagement';

export interface EmailBlock {
  type: 'heading' | 'paragraph' | 'bullets';
  text?: string;
  items?: string[];
}

export interface EmailCta {
  label: string;
  url_placeholder: string;
}

export interface VideoScriptBeat {
  index: number;
  start_s: number;
  end_s: number;
  voiceover: string;
  on_screen_text: string;
  shot_direction: string;
  b_roll: string;
}

export interface SeoIssue {
  severity: 'critical' | 'warning' | 'suggestion';
  code: string;
  message: string;
}

export interface SeoReport {
  score: number;
  issues: SeoIssue[];
}

export interface ContentOutlineItem {
  h2: string;
  h3: string[];
}

export interface ContentDocMetadata {
  slug?: string;
  meta_description?: string;
  excerpt?: string;
  keywords?: string[];
  outline?: ContentOutlineItem[];
  reading_time_min?: number;
  seo?: SeoReport;
  subject?: string;
  subject_variants?: string[];
  preheader?: string;
  blocks?: EmailBlock[];
  cta?: EmailCta;
  plain_text?: string;
  objective?: EmailObjective;
  html?: string;
  hook?: string;
  concept?: string;
  duration_s?: number;
  beats?: VideoScriptBeat[];
  hashtags?: string[];
  audio_suggestion?: string;
}

export interface ContentImage {
  id: string;
  image_url: string;
  model: string;
  selected: boolean;
  slide_index: number;
  slide_text: string | null;
}

export interface SimilarContent {
  id: string;
  title: string;
  created_at: string;
  thumbnail_url: string | null;
  distance: number;
  content_type?: ContentType;
  medium?: ContentMedium;
}

export interface Content {
  id: string;
  workspace_id: string;
  status: ContentStatus;
  title: string;
  caption: string;
  content_type: ContentType;
  medium?: ContentMedium;
  slide_count: number | null;
  body: string | null;
  doc_metadata: ContentDocMetadata | null;
  failure_code: string | null;
  images: ContentImage[];
  similar_contents: SimilarContent[];
  created_at: string;
  updated_at: string;
}

export interface ContentListItem {
  id: string;
  title: string;
  caption_preview: string;
  status: ContentStatus;
  thumbnail_url: string | null;
  created_at: string;
  content_type?: ContentType;
  medium?: ContentMedium;
}

export interface ContentListResponse {
  items: ContentListItem[];
  next_cursor: string | null;
  has_more: boolean;
}

export interface MarkReadyResponse {
  id: string;
  status: ContentStatus;
  updated_at: string;
}

export interface UpdateContentRequest {
  title?: string;
  caption?: string;
  subject?: string;
}

export interface UpdateContentResponse {
  id: string;
  title: string;
  caption: string;
  status: ContentStatus;
  updated_at: string;
}

export interface UpdateImagesRequest {
  selected_ids: string[];
}

export interface UpdateImagesResponse {
  updated: number;
}

export interface RegenerateImagesRequest {
  instructions?: string;
  image_model?: string;
}

export interface RegenerateImagesResponse {
  content_id: string;
  status: ContentStatus;
}

export interface RetryImagesResponse {
  content_id: string;
  status: ContentStatus;
}

export interface GenerateContentRequest {
  workspace_id: string;
  topic: string;
  content_type: ContentType;
  slide_count?: number;
  with_text?: boolean;
  target_keywords?: string[];
  word_count?: number;
  objective?: EmailObjective;
  include_hero_image?: boolean;
  duration_s?: number;
  storyboard?: boolean;
  image_model?: string;
}

export interface GenerateContentResponse {
  content_id: string;
  status: ContentStatus;
}

export interface ImageModelOption {
  id: string;
  provider: string;
  label: string;
  supports_reference: boolean;
}

export interface ImageModelsListResponse {
  options: ImageModelOption[];
}

export const TERMINAL_STATUSES: ContentStatus[] = ['draft', 'failed', 'review', 'approved', 'ready', 'archived'];
