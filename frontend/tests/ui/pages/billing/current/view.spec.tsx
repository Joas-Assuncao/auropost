import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { BillingCurrentView } from '@pages/billing/current/view';
import type { BillingCurrentModel } from '@pages/billing/current/model';
import type { Subscription } from '@services/billing/types';

vi.mock('@services/workspace/hooks/use-selected-workspace', () => ({
  useSelectedWorkspace: () => ({
    selectedWorkspaceId: 'workspace-1',
    setSelectedWorkspaceId: vi.fn(),
    workspaces: [],
    isLoading: false,
  }),
}));

vi.mock('@services/auth/hooks/use-auth', () => ({
  useAuth: () => ({ user: { email: 'john.doe@company.com' } }),
}));

function buildSubscription(overrides: Partial<Subscription> = {}): Subscription {
  return {
    id: 'sub_1',
    plan_id: 'plan_1',
    plan_name: 'Starter',
    lookup_key: 'starter_monthly',
    status: 'active',
    current_period_end: '2026-10-19T12:00:00Z',
    trial_end: null,
    cancel_at_period_end: false,
    cancel_at: null,
    ...overrides,
  };
}

function buildModel(overrides: Partial<BillingCurrentModel> = {}): BillingCurrentModel {
  return {
    subscription: buildSubscription(),
    isLoading: false,
    currentPlan: undefined,
    trialDaysLeft: null,
    onManageSubscription: vi.fn(),
    onChangePlan: vi.fn(),
    portalPending: false,
    ...overrides,
  };
}

async function renderWithRouter(model: BillingCurrentModel) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const rootRoute = createRootRoute({ component: () => <BillingCurrentView {...model} /> });
  const router = createRouter({ routeTree: rootRoute, history: createMemoryHistory() });
  await router.load();
  return render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
}

describe('Component: BillingCurrentView', () => {
  it('does not show the cancellation notice for an active subscription without scheduled cancellation', async () => {
    // Arrange & Act
    await renderWithRouter(buildModel());

    // Assert
    expect(screen.queryByText(/will run until/i)).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Manage subscription' })).toBeInTheDocument();
  });

  it('shows the cancellation notice with the formatted end date when cancel_at_period_end is true', async () => {
    // Arrange
    const model = buildModel({
      subscription: buildSubscription({ cancel_at_period_end: true, cancel_at: '2026-10-19T12:00:00Z' }),
    });

    // Act
    await renderWithRouter(model);

    // Assert
    expect(screen.getByText(/will run until/i)).toBeInTheDocument();
    expect(screen.getAllByText(/19 de outubro de 2026/i).length).toBeGreaterThan(0);
  });

  it('shows a reactivate action instead of manage subscription when cancellation is scheduled', async () => {
    // Arrange
    const model = buildModel({
      subscription: buildSubscription({ cancel_at_period_end: true, cancel_at: '2026-10-19T12:00:00Z' }),
    });

    // Act
    await renderWithRouter(model);

    // Assert
    expect(screen.getByRole('button', { name: 'Reactivate subscription' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Manage subscription' })).not.toBeInTheDocument();
  });

  it('does not show the cancellation notice when cancel_at is missing even if the flag is true', async () => {
    // Arrange
    const model = buildModel({
      subscription: buildSubscription({ cancel_at_period_end: true, cancel_at: null }),
    });

    // Act
    await renderWithRouter(model);

    // Assert
    expect(screen.queryByText(/will run until/i)).not.toBeInTheDocument();
  });
});
