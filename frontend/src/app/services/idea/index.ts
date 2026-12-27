import { createIdea } from './create';
import { listIdeas } from './list';
import { getIdeaById } from './get-by-id';
import { getPresignedUrl } from './get-presigned-url';
import { updateIdea } from './update';
import { updateIdeaStatus } from './update-status';
import { deleteIdea } from './delete';
import { deleteReferenceFile } from './delete-reference-file';

export const ideaService = {
  createIdea,
  listIdeas,
  getIdeaById,
  getPresignedUrl,
  updateIdea,
  updateIdeaStatus,
  deleteIdea,
  deleteReferenceFile,
};
