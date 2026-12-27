import { createFileRoute, Outlet, redirect } from '@tanstack/react-router';
import { tokenStore } from '@services/auth/token-store';

export const Route = createFileRoute('/_guest')({
  beforeLoad: () => {
    if (tokenStore.getIdToken()) {
      throw redirect({ to: '/dashboard' });
    }
  },
  component: () => <Outlet />,
});
