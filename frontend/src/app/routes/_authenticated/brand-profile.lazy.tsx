import { createLazyFileRoute } from '@tanstack/react-router';
import { BrandProfilePage } from '@pages/brand-profile';

export const Route = createLazyFileRoute('/_authenticated/brand-profile')({
  component: BrandProfilePage,
});
