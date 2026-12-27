import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { httpClient } from "@services/http-client";
import { ONBOARDING_QUERY_KEYS } from "./hooks/query-keys";

export interface IDemoContentItem {
  id: string;
  content_type: "feed" | "story" | "copy";
  body: string;
  status: "draft" | "approved" | "regenerated";
  version: number;
}

export interface IStep5Status {
  generation_status: "pending" | "running" | "done" | "failed";
  brand_voice_score: number;
  pieces_ready: boolean;
}

export interface IStep5ContentResponse {
  pieces: IDemoContentItem[];
}

export async function triggerGeneration(): Promise<{ workspace_id: string; generation_queued: boolean }> {
  const { data } = await httpClient.post("/onboarding/step/5/generate");
  return data;
}

export async function getGenerationStatus(): Promise<IStep5Status> {
  const { data } = await httpClient.get<IStep5Status>("/onboarding/step/5/status");
  return data;
}

export async function getContent(): Promise<IStep5ContentResponse> {
  const { data } = await httpClient.get<IStep5ContentResponse>("/onboarding/step/5/content");
  return data;
}

export async function approveContent(id: string): Promise<{ id: string; status: string }> {
  const { data } = await httpClient.put(`/onboarding/step/5/content/${id}/approve`);
  return data;
}

export async function regenerateContent(id: string): Promise<{ id: string; version: number; status: string }> {
  const { data } = await httpClient.post(`/onboarding/step/5/content/${id}/regenerate`);
  return data;
}

export interface ICompleteOnboardingResponse {
  workspace_id: string;
  onboarding_step: number;
  trial?: { trial_end: string; post_quota: number };
}

export async function completeOnboarding(): Promise<ICompleteOnboardingResponse> {
  const { data } = await httpClient.put("/onboarding/step/5/complete");
  return data;
}

const MAX_POLL_ATTEMPTS = 9; // 9 × 10s = 90s max

export function useGenerationStatusQuery() {
  return useQuery({
    queryKey: ONBOARDING_QUERY_KEYS.step5Status,
    queryFn: getGenerationStatus,
    refetchInterval: (query) => {
      const status = query.state.data?.generation_status;
      if (status !== "running" && status !== "pending") return false;
      if (query.state.dataUpdateCount >= MAX_POLL_ATTEMPTS) return false;
      return 10000;
    },
    staleTime: 5 * 1000,
  });
}

export function useStep5ContentQuery() {
  return useQuery({
    queryKey: ONBOARDING_QUERY_KEYS.step5Content,
    queryFn: getContent,
    select: (data) => data.pieces,
    staleTime: 30 * 1000,
  });
}

export function useApproveContent() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: approveContent,
    onSuccess: () => qc.invalidateQueries({ queryKey: ONBOARDING_QUERY_KEYS.step5Content }),
  });
}

export function useRegenerateContent() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: regenerateContent,
    onSuccess: () => qc.invalidateQueries({ queryKey: ONBOARDING_QUERY_KEYS.step5Content }),
  });
}
