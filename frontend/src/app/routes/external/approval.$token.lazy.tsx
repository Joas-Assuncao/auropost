import { createLazyFileRoute } from '@tanstack/react-router';
import { ExternalApprovalPage } from '@pages/external-approval';

export const Route = createLazyFileRoute('/external/approval/$token')({
  component: ExternalApprovalPage,
});
