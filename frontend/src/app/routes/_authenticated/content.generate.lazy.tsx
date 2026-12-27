import { createLazyFileRoute } from '@tanstack/react-router';
import { ContentGeneratePage } from '@pages/content-generate';

export const Route = createLazyFileRoute('/_authenticated/content/generate')({
  component: ContentGeneratePage,
});
