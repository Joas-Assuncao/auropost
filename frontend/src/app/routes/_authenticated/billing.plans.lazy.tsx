import { createLazyFileRoute } from '@tanstack/react-router';
import { BillingPlansPage } from '@pages/billing/plans';

export const Route = createLazyFileRoute('/_authenticated/billing/plans')({
  component: BillingPlansPage,
});
