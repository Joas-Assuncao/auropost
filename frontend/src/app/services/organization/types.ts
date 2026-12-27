export interface Organization {
  id: string;
  name: string;
  created_at: string;
}

export interface OrganizationMember {
  id: string;
  user_id: string;
  user_name: string;
  user_email: string;
  role: string;
  joined_at: string;
}

export interface OrganizationInvite {
  id: string;
  email: string;
  role: string;
  expires_at: string;
  created_at: string;
}

export interface InvitePreview {
  organization_name: string;
  email: string;
  role: string;
  expires_at: string;
  status: 'pending' | 'accepted' | 'revoked' | 'expired';
}

export interface SendInviteInput {
  email: string;
}

export interface AcceptInviteResponse {
  organization_id: string;
  role: string;
}
