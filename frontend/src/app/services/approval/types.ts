export interface Approver {
  id: string;
  user_id: string;
  user_name: string;
  user_email: string;
  position: number;
  assigned_at: string;
  assigned_by: string;
}

export interface ApproverListResponse {
  approvers: Approver[];
}

export interface ApprovalEvent {
  id: string;
  actor_type: 'internal_user' | 'external_client' | 'system';
  actor_user_id: string | null;
  actor_user_name: string | null;
  actor_external_email: string | null;
  actor_external_name: string | null;
  event_type: 'requested' | 'approved' | 'rejected' | 'link_created' | 'link_accessed' | 'link_expired';
  note: string | null;
  created_at: string;
}

export interface ApprovalHistoryResponse {
  events: ApprovalEvent[];
}

export interface AssignApproversRequest {
  user_ids: string[];
}

export interface CreateExternalLinkRequest {
  expires_in_days: number;
  client_email?: string;
  client_name?: string;
}

export interface ExternalLink {
  id: string;
  portal_url: string;
  expires_at: string;
  client_email: string | null;
  client_name: string | null;
}
