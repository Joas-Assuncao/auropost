import { createLazyFileRoute } from '@tanstack/react-router';
import { RegisterPage } from '@pages/auth/register';

export const Route = createLazyFileRoute('/_guest/register')({
  component: RegisterPage,
});
