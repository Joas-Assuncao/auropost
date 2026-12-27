import { createLazyFileRoute } from '@tanstack/react-router';
import { LoginPage } from '@pages/auth/login';

export const Route = createLazyFileRoute('/_guest/login')({
  component: LoginPage,
});
