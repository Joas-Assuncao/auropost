import { httpClient } from '@services/http-client';
import type {
  ApproveItemResponse,
  EditorialPlan,
  EditorialPlansListResponse,
  RejectItemRequest,
  RejectItemResponse,
  ReplanWithFeedbackRequest,
  ReplanWithFeedbackResponse,
  UnseenPlanResponse,
} from './types';

export const planningService = {
  listByWorkspace,
  getPlan,
  getUnseenPlan,
  markSeen,
  approveItem,
  rejectItem,
  replanWithFeedback,
};

async function listByWorkspace(workspaceId: string): Promise<EditorialPlansListResponse> {
  const { data } = await httpClient.get<EditorialPlansListResponse>(
    `/workspaces/${workspaceId}/editorial-plans`,
  );
  return data;
}

async function getPlan(planId: string): Promise<EditorialPlan> {
  const { data } = await httpClient.get<EditorialPlan>(`/editorial-plans/${planId}`);
  return data;
}

async function getUnseenPlan(workspaceId: string): Promise<UnseenPlanResponse> {
  const { data } = await httpClient.get<UnseenPlanResponse>(
    `/workspaces/${workspaceId}/editorial-plans/unseen`,
  );
  return data;
}

async function markSeen(planId: string): Promise<void> {
  await httpClient.post(`/editorial-plans/${planId}/mark-seen`);
}

async function approveItem(itemId: string): Promise<ApproveItemResponse> {
  const { data } = await httpClient.post<ApproveItemResponse>(
    `/editorial-plan-items/${itemId}/approve`,
  );
  return data;
}

async function rejectItem(itemId: string, body: RejectItemRequest): Promise<RejectItemResponse> {
  const { data } = await httpClient.post<RejectItemResponse>(
    `/editorial-plan-items/${itemId}/reject`,
    body,
  );
  return data;
}

async function replanWithFeedback(
  planId: string,
  body: ReplanWithFeedbackRequest,
): Promise<ReplanWithFeedbackResponse> {
  const { data } = await httpClient.post<ReplanWithFeedbackResponse>(
    `/editorial-plans/${planId}/replan`,
    body,
  );
  return data;
}
