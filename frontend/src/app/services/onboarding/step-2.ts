import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { httpClient } from "@services/http-client";
import { ONBOARDING_QUERY_KEYS } from "./hooks/query-keys";

export interface IStep2Data {
  workspace_id: string;
  analysis_status: "pending" | "running" | "done" | "failed";
  voice_tones: string[] | null;
  color_palette: string[] | null;
  visual_style: string | null;
  approved_vocabulary: string[] | null;
  forbidden_terms: string[] | null;
  positioning: string | null;
  business_description: string | null;
  products_services: string | null;
  logo_url: string | null;
  ai_generated_fields: Record<string, boolean> | null;
  anchor_image_url: string | null;
  anchor_description: string | null;
  anchor_status: "pending" | "processing" | "done" | "failed";
}

export interface IStep2PutRequest {
  voice_tones?: string[] | null;
  color_palette?: string[] | null;
  visual_style?: string | null;
  approved_vocabulary?: string[] | null;
  forbidden_terms?: string[] | null;
  positioning?: string | null;
  business_description?: string | null;
  products_services?: string | null;
  logo_url?: string | null;
  advance_to?: number;
  edited_fields?: string[];
}

export interface IStep2PutResponse {
  workspace_id: string;
  onboarding_step: number;
}

export async function getStep2(): Promise<IStep2Data> {
  const { data } = await httpClient.get<IStep2Data>("/onboarding/step/2");
  return data;
}

export async function saveStep2(payload: IStep2PutRequest): Promise<IStep2PutResponse> {
  const { data } = await httpClient.put<IStep2PutResponse>("/onboarding/step/2", payload);
  return data;
}

export function useStep2Query() {
  const data = useQuery({
    queryKey: ONBOARDING_QUERY_KEYS.step2,
    queryFn: getStep2,
    refetchInterval: (query) => {
      const status = query.state.data?.analysis_status;
      return status === "running" || status === "pending" ? 5000 : false;
    },
    staleTime: 10 * 1000,
  });
  return data;
}

export function useSaveStep2() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: saveStep2,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ONBOARDING_QUERY_KEYS.step2 });
      queryClient.invalidateQueries({ queryKey: ONBOARDING_QUERY_KEYS.status });
    },
  });
}
