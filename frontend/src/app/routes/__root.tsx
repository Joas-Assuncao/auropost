import { createRootRoute, Outlet } from '@tanstack/react-router';
import { QueryClientProvider } from '@tanstack/react-query';
import { queryClient } from '@lib/query-client';
import { ThemeProvider } from '@app/contexts/theme';
import { ConsentProvider } from '@app/contexts/consent';
import { CookieConsent } from '@ui/components/cookie-consent';

export const Route = createRootRoute({
  component: () => (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <ConsentProvider>
          <Outlet />
          <CookieConsent />
        </ConsentProvider>
      </ThemeProvider>
    </QueryClientProvider>
  ),
});
