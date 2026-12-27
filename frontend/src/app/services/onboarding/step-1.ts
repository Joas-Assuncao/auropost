import { httpClient } from "@services/http-client";

export interface IStep1Data {
  name: string;
  industry: string;
  timezone: string;
  logo_url?: string | null;
  site_url?: string | null;
  instagram_url?: string | null;
}

export interface IStep1Response {
  workspace_id: string;
  onboarding_step: number;
  analysis_queued: boolean;
}

export interface ILogoUploadUrlRequest {
  content_type: string;
  workspace_id: string;
}

export interface ILogoUploadUrlResponse {
  upload_url: string;
  logo_url: string;
}

export async function saveStep1(data: IStep1Data): Promise<IStep1Response> {
  const { data: response } = await httpClient.put<IStep1Response>("/onboarding/step/1", data);
  return response;
}

export async function getLogoUploadUrl(
  payload: ILogoUploadUrlRequest,
): Promise<ILogoUploadUrlResponse> {
  const { data } = await httpClient.post<ILogoUploadUrlResponse>(
    "/media/logo-upload-url",
    payload,
  );
  return data;
}

export async function uploadLogoToS3(uploadUrl: string, file: File): Promise<void> {
  const response = await fetch(uploadUrl, {
    method: "PUT",
    headers: { "Content-Type": file.type },
    body: file,
  });
  if (!response.ok) {
    throw new Error(`S3 upload failed: ${response.status}`);
  }
}
