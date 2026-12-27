import type { IIdea, IIdeaReferenceFile } from '@app/entities/idea.entity';

// eslint-disable-next-line @typescript-eslint/no-explicit-any
function mapReferenceFile(raw: any): IIdeaReferenceFile {
  return {
    id: raw.id,
    ideaId: raw.idea_id,
    fileName: raw.file_name,
    fileType: raw.file_type,
    fileSize: raw.file_size,
    s3Key: raw.s3_key,
    s3Bucket: raw.s3_bucket,
    signedUrl: raw.signed_url,
    createdAt: raw.created_at,
  };
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export function mapIdea(raw: any): IIdea {
  return {
    id: raw.id,
    workspaceId: raw.workspace_id,
    createdBy: raw.created_by,
    title: raw.title,
    description: raw.description,
    status: raw.status,
    priority: raw.priority,
    channelSuggestions: raw.channel_suggestions ?? [],
    referenceUrl: raw.reference_url ?? null,
    referenceFiles: (raw.reference_files ?? []).map(mapReferenceFile),
    createdAt: raw.created_at,
    updatedAt: raw.updated_at,
  };
}
