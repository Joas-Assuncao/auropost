import { httpClient } from '@services/http-client';
import type { IIdeaPresignedUrlRequest, IIdeaPresignedUrlResponse } from '@app/entities/idea.entity';

export async function getPresignedUrl(
  ideaId: string,
  input: IIdeaPresignedUrlRequest,
): Promise<IIdeaPresignedUrlResponse> {
  const { data } = await httpClient.post<{
    upload_url: string;
    s3_key: string;
    s3_bucket: string;
    file_id: string;
    expires_in: number;
  }>(`/ideas/${ideaId}/reference-files/presigned-url`, {
    file_name: input.fileName,
    file_type: input.fileType,
    file_size: input.fileSize,
  });
  return {
    uploadUrl: data.upload_url,
    s3Key: data.s3_key,
    s3Bucket: data.s3_bucket,
    fileId: data.file_id,
    expiresIn: data.expires_in,
  };
}
