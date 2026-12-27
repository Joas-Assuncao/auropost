import type { ContentMedium, ContentType } from '@services/content/types';

export interface CommemoratveDate {
  name: string;
  description: string | null;
}

export interface PlanItemContent {
  id: string;
  title: string;
  caption: string;
  concept: string | null;
  visual_format: string | null;
  creative_brief: string | null;
  status: string;
  image_url: string | null;
  content_type?: ContentType;
  medium?: ContentMedium;
}

export interface EditorialPlanItem {
  id: string;
  planned_date: string;
  position: number;
  rationale: string | null;
  approval_status: 'pending' | 'approved' | 'rejected';
  rejected_parts: string[] | null;
  revision_note: string | null;
  revision_count: number;
  briefing_revision_count: number;
  commemorative_date: CommemoratveDate | null;
  content: PlanItemContent | null;
}

export interface EditorialPlan {
  id: string;
  workspace_id: string;
  period_start: string;
  period_end: string;
  status: 'pending' | 'generating' | 'ready' | 'failed' | 'expired';
  title: string | null;
  summary: string | null;
  planned_count: number;
  seen_at: string | null;
  created_at: string;
  items?: EditorialPlanItem[];
}

export interface EditorialPlansListResponse {
  plans: EditorialPlan[];
}

export interface UnseenPlanResponse {
  unseen: boolean;
  plan: { id: string; title: string | null; planned_count: number } | null;
}

export interface ApproveItemResponse {
  ok: boolean;
  content_id: string;
  status: string;
}

export interface RejectItemRequest {
  rejected_parts: string[];
  revision_note?: string;
}

export interface RejectItemResponse {
  ok: boolean;
  content_id: string;
  revision_count: number;
  updated_parts: string[];
}

export interface ReplanWithFeedbackRequest {
  feedback: string;
}

export interface ReplanWithFeedbackResponse {
  ok: boolean;
  replanned_count: number;
}
