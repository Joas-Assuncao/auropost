import { httpClient } from '@services/http-client';
import type {
  ApprovalHistoryResponse,
  ApproverListResponse,
  AssignApproversRequest,
  CreateExternalLinkRequest,
  ExternalLink,
} from './types';

export const approvalService = {
  listApprovers,
  assignApprovers,
  listEvents,
  createExternalLink,
  revokeExternalLink,
};

async function listApprovers(scheduleId: string): Promise<ApproverListResponse> {
  const { data } = await httpClient.get<ApproverListResponse>(`/schedules/${scheduleId}/approvers`);
  return data;
}

async function assignApprovers(
  scheduleId: string,
  payload: AssignApproversRequest,
): Promise<ApproverListResponse> {
  const { data } = await httpClient.post<ApproverListResponse>(
    `/schedules/${scheduleId}/approvers`,
    payload,
  );
  return data;
}

async function listEvents(scheduleId: string): Promise<ApprovalHistoryResponse> {
  const { data } = await httpClient.get<ApprovalHistoryResponse>(
    `/schedules/${scheduleId}/events`,
  );
  return data;
}

async function createExternalLink(
  scheduleId: string,
  payload: CreateExternalLinkRequest,
): Promise<ExternalLink> {
  const { data } = await httpClient.post<ExternalLink>(
    `/schedules/${scheduleId}/external-links`,
    payload,
  );
  return data;
}

async function revokeExternalLink(scheduleId: string, linkId: string): Promise<void> {
  await httpClient.delete(`/schedules/${scheduleId}/external-links/${linkId}`);
}
