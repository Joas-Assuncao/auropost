import { createLazyFileRoute } from '@tanstack/react-router';
import { InviteAcceptPage } from '@pages/invite-accept';

export const Route = createLazyFileRoute('/invite/$token')({
  component: InviteAcceptPage,
});
