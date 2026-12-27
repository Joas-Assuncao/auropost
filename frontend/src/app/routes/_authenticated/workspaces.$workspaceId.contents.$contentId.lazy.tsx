import { createLazyFileRoute } from '@tanstack/react-router';
import { ContentDetailsPage } from '@pages/content-details';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/contents/$contentId')({
  component: ContentDetailsPage,
});
