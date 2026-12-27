import { createLazyFileRoute } from '@tanstack/react-router';
import { DashboardPage } from '@pages/dashboard';

export const Route = createLazyFileRoute('/_authenticated/dashboard')({
  component: DashboardPage,
});
