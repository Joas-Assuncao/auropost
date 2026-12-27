import { createLazyFileRoute } from '@tanstack/react-router';
import { BillingCurrentPage } from '@pages/billing/current';

export const Route = createLazyFileRoute('/_authenticated/billing/')({
  component: BillingCurrentPage,
});
