import { httpClient } from '@services/http-client';
import { publicHttpClient } from '@services/public-http-client';
import type {
  AcceptInviteResponse,
  InvitePreview,
  Organization,
  OrganizationInvite,
  OrganizationMember,
  SendInviteInput,
} from './types';

export const organizationService = {
  getMe,
  listMembers,
  listInvites,
  sendInvite,
  revokeInvite,
  previewInvite,
  acceptInvite,
};

async function getMe(): Promise<Organization> {
  const { data } = await httpClient.get<Organization>('/organizations/me');
  return data;
}

async function listMembers(orgId: string): Promise<OrganizationMember[]> {
  const { data } = await httpClient.get<{ members: OrganizationMember[] }>(
    `/organizations/${orgId}/members`,
  );
  return data.members;
}

async function listInvites(orgId: string): Promise<OrganizationInvite[]> {
  const { data } = await httpClient.get<{ invites: OrganizationInvite[] }>(
    `/organizations/${orgId}/invites`,
  );
  return data.invites;
}

async function sendInvite(orgId: string, input: SendInviteInput): Promise<OrganizationInvite> {
  const { data } = await httpClient.post<OrganizationInvite>(
    `/organizations/${orgId}/invites`,
    input,
  );
  return data;
}

async function revokeInvite(orgId: string, inviteId: string): Promise<void> {
  await httpClient.delete(`/organizations/${orgId}/invites/${inviteId}`);
}

async function previewInvite(token: string): Promise<InvitePreview> {
  const { data } = await publicHttpClient.get<InvitePreview>(`/invites/${token}`);
  return data;
}

async function acceptInvite(token: string): Promise<AcceptInviteResponse> {
  const { data } = await httpClient.post<AcceptInviteResponse>(`/invites/${token}/accept`, {});
  return data;
}
