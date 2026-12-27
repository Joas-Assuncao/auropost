import { createLazyFileRoute } from '@tanstack/react-router';
import { IdeaBankPage } from '@pages/idea-bank';

export const Route = createLazyFileRoute('/_authenticated/idea-bank')({
  component: IdeaBankPage,
});
