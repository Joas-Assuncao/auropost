export type IdeaStatus = "suggested" | "approved" | "in_calendar" | "rejected" | "archived"
export type IdeaPriority = "low" | "medium" | "high" | "urgent"
export type IdeaChannel = "instagram" | "facebook" | "linkedin" | "twitter" | "tiktok"

export interface IIdeaReferenceFile {
  id: string
  ideaId: string
  fileName: string
  fileType: string
  fileSize: number
  s3Key: string
  s3Bucket: string
  signedUrl?: string
  createdAt: string
}

export interface IIdea {
  id: string
  workspaceId: string
  createdBy: string
  title: string
  description: string
  status: IdeaStatus
  priority: IdeaPriority
  channelSuggestions: IdeaChannel[]
  referenceUrl: string | null
  referenceFiles: IIdeaReferenceFile[]
  createdAt: string
  updatedAt: string
}

export interface ICreateIdeaInput {
  workspaceId: string
  title: string
  description: string
  priority: IdeaPriority
  channelSuggestions?: IdeaChannel[]
  referenceUrl?: string | null
}

export interface IUpdateIdeaInput {
  title?: string
  description?: string
  priority?: IdeaPriority
  channelSuggestions?: IdeaChannel[]
  referenceUrl?: string | null
}

export interface IUpdateIdeaStatusInput {
  status: IdeaStatus
}

export interface IGetIdeasParams {
  workspaceId: string
  status?: IdeaStatus
  priority?: IdeaPriority
  channel?: IdeaChannel
  search?: string
  cursor?: string
  limit?: number
}

export interface IIdeaPresignedUrlRequest {
  fileName: string
  fileType: string
  fileSize: number
}

export interface IIdeaPresignedUrlResponse {
  uploadUrl: string
  s3Key: string
  s3Bucket: string
  fileId: string
  expiresIn: number
}

export interface IIdeaListResponse {
  ideas: IIdea[]
  total: number
  next_cursor: string | null
  has_more: boolean
}

export interface IIdeaGenerationContext {
  ideaId: string
  title: string
  description: string
  channelSuggestions: IdeaChannel[]
  referenceFileUrls: string[]
}
