import { httpClient } from "@services/http-client";

export interface IPersona {
  id: string;
  workspace_id: string;
  name: string;
  description: string | null;
  age_range: string | null;
  preferred_channels: string[] | null;
  pain_points: string[] | null;
  is_ai_generated: boolean;
}

export interface IPersonaListResponse {
  personas: IPersona[];
}

export interface ICreatePersonaInput {
  name: string;
  description?: string;
  age_range?: string;
  preferred_channels?: string[];
  pain_points?: string[];
}

export interface IUpdatePersonaInput {
  name?: string;
  description?: string;
  age_range?: string;
  preferred_channels?: string[];
  pain_points?: string[];
}

export async function listPersonas(): Promise<IPersonaListResponse> {
  const { data } = await httpClient.get<IPersonaListResponse>("/onboarding/step/3/personas");
  return data;
}

export async function createPersona(input: ICreatePersonaInput): Promise<IPersona> {
  const { data } = await httpClient.post<IPersona>("/onboarding/step/3/personas", input);
  return data;
}

export async function updatePersona(id: string, input: IUpdatePersonaInput): Promise<IPersona> {
  const { data } = await httpClient.put<IPersona>(`/onboarding/step/3/personas/${id}`, input);
  return data;
}

export async function deletePersona(id: string): Promise<void> {
  await httpClient.delete(`/onboarding/step/3/personas/${id}`);
}

export async function advanceStep3(): Promise<{ workspace_id: string; onboarding_step: number }> {
  const { data } = await httpClient.put<{ workspace_id: string; onboarding_step: number }>(
    "/onboarding/step/3",
  );
  return data;
}
