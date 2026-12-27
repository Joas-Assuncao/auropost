import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { WorkspacesView } from '@pages/workspaces/view';
import type { Workspace } from '@services/workspace/types';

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

vi.mock('@components/layout/sidebar', () => ({
  Sidebar: () => null,
}));

vi.mock('@components/layout/top-bar', () => ({
  TopBar: () => null,
}));

const MOCK_WORKSPACES: Workspace[] = [
  { id: 'ws-1', name: 'Fashion Brand', industry: 'fashion', organization_id: 'org-1' },
  { id: 'ws-2', name: 'Tech Startup', industry: 'technology', organization_id: 'org-1' },
];

const DEFAULT_PROPS = {
  workspaces: MOCK_WORKSPACES,
  isLoading: false,
  isPending: false,
  error: null,
  startNewWorkspaceOnboarding: vi.fn(async () => undefined),
  onWorkspaceClick: vi.fn(),
};

async function renderWithRouter(ui: React.ReactElement) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const rootRoute = createRootRoute({ component: () => <>{ui}</> });
  const router = createRouter({ routeTree: rootRoute, history: createMemoryHistory() });
  await router.load();
  return render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
}

describe('Component: WorkspacesView', () => {
  describe('rendering', () => {
    it('renders the page title', async () => {
      await renderWithRouter(<WorkspacesView {...DEFAULT_PROPS} />);

      expect(screen.getByRole('heading', { level: 2 })).toBeInTheDocument();
    });

    it('renders workspace cards when workspaces list is populated', async () => {
      await renderWithRouter(<WorkspacesView {...DEFAULT_PROPS} />);

      expect(screen.getByText('Fashion Brand')).toBeInTheDocument();
      expect(screen.getByText('Tech Startup')).toBeInTheDocument();
    });

    it('renders empty state when workspaces list is empty', async () => {
      await renderWithRouter(<WorkspacesView {...DEFAULT_PROPS} workspaces={[]} />);

      expect(screen.queryByText('Fashion Brand')).not.toBeInTheDocument();
    });
  });

  describe('loading state', () => {
    it('shows loading indicator when isLoading is true', async () => {
      await renderWithRouter(<WorkspacesView {...DEFAULT_PROPS} isLoading={true} workspaces={[]} />);

      expect(screen.getByRole('status')).toBeInTheDocument();
    });
  });

  describe('error state', () => {
    it('shows error alert when error prop is set', async () => {
      await renderWithRouter(<WorkspacesView {...DEFAULT_PROPS} error="Something went wrong" />);

      expect(screen.getByRole('alert')).toHaveTextContent('Something went wrong');
    });
  });

  describe('interactions', () => {
    it('calls startNewWorkspaceOnboarding when create button is clicked', async () => {
      const user = userEvent.setup();
      const startNewWorkspaceOnboarding = vi.fn(async () => undefined);
      await renderWithRouter(
        <WorkspacesView {...DEFAULT_PROPS} startNewWorkspaceOnboarding={startNewWorkspaceOnboarding} />,
      );

      await user.click(screen.getAllByRole('button')[0]);

      expect(startNewWorkspaceOnboarding).toHaveBeenCalledTimes(1);
    });

    it('calls onWorkspaceClick when a workspace card is clicked', async () => {
      const user = userEvent.setup();
      const onWorkspaceClick = vi.fn();
      await renderWithRouter(<WorkspacesView {...DEFAULT_PROPS} onWorkspaceClick={onWorkspaceClick} />);

      await user.click(screen.getByText('Fashion Brand'));

      expect(onWorkspaceClick).toHaveBeenCalledWith('ws-1');
    });
  });
});
