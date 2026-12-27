import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { WorkspaceIntegrationsView } from '@pages/workspace-integrations/view';
import { PLATFORM_META } from '@pages/workspace-integrations/schema';
import type { ConnectedAccount, SocialPlatform } from '@services/integrations/types';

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

type Model = Parameters<typeof WorkspaceIntegrationsView>[0];

function buildModel(overrides: Partial<Model> = {}): Model {
  const accountsByPlatform = new Map<SocialPlatform, ConnectedAccount>();
  return {
    workspaceId: 'ws-1',
    isLoading: false,
    isDisconnecting: false,
    connectingPlatform: null,
    errorMessage: null,
    successMessage: null,
    planningBanner: false,
    platforms: PLATFORM_META,
    accountsByPlatform,
    onConnect: vi.fn(),
    onDisconnect: vi.fn(),
    onBackClick: vi.fn(),
    ...overrides,
  };
}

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

describe('Component: WorkspaceIntegrationsView', () => {
  describe('rendering', () => {
    it('renders one card per supported platform', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceIntegrationsView {...buildModel()} />);

      // Assert
      expect(screen.getByText(/Instagram/i)).toBeInTheDocument();
      expect(screen.getByText(/Facebook/i)).toBeInTheDocument();
      expect(screen.getByText(/LinkedIn/i)).toBeInTheDocument();
      expect(screen.getByText(/X \(Twitter\)/i)).toBeInTheDocument();
    });

    it('shows loading indicator when isLoading is true', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceIntegrationsView {...buildModel({ isLoading: true })} />);

      // Assert
      expect(screen.getByRole('status')).toBeInTheDocument();
    });

    it('shows username and Disconnect button for connected platform', async () => {
      // Arrange
      const accountsByPlatform = new Map<SocialPlatform, ConnectedAccount>([
        ['instagram', {
          platform: 'instagram',
          username: '@brand',
          external_id: 'ig-1',
          connected_at: '2026-05-02T12:00:00Z',
          token_expires_at: null,
          capabilities: { publish: true, insights: true },
          reconnect_required: false,
        }],
      ]);

      // Act
      await renderWithRouter(<WorkspaceIntegrationsView {...buildModel({ accountsByPlatform })} />);

      // Assert
      expect(screen.getByText(/@brand/)).toBeInTheDocument();
      expect(screen.getAllByRole('button', { name: /disconnect|desconectar|desconnect/i }).length).toBeGreaterThan(0);
    });
  });

  describe('interactions', () => {
    it('calls onConnect when Connect button is clicked', async () => {
      // Arrange
      const onConnect = vi.fn();
      const user = userEvent.setup();

      // Act
      await renderWithRouter(<WorkspaceIntegrationsView {...buildModel({ onConnect })} />);
      const connectButtons = screen.getAllByRole('button', { name: /connect|conectar/i });
      await user.click(connectButtons[0]);

      // Assert
      expect(onConnect).toHaveBeenCalledTimes(1);
    });

    it('calls onDisconnect for the connected platform', async () => {
      // Arrange
      const onDisconnect = vi.fn();
      const accountsByPlatform = new Map<SocialPlatform, ConnectedAccount>([
        ['linkedin', {
          platform: 'linkedin',
          username: 'John Doe',
          external_id: 'li-1',
          connected_at: '2026-05-02T12:00:00Z',
          token_expires_at: null,
          capabilities: { publish: true, insights: false },
          reconnect_required: false,
        }],
      ]);
      const user = userEvent.setup();

      // Act
      await renderWithRouter(<WorkspaceIntegrationsView {...buildModel({ accountsByPlatform, onDisconnect })} />);
      const disconnectButton = screen.getByRole('button', { name: /disconnect|desconectar/i });
      await user.click(disconnectButton);

      // Assert
      expect(onDisconnect).toHaveBeenCalledWith('linkedin');
    });
  });

  describe('feedback states', () => {
    it('shows error banner when errorMessage is provided', async () => {
      // Arrange & Act
      await renderWithRouter(
        <WorkspaceIntegrationsView {...buildModel({ errorMessage: 'Something failed' })} />,
      );

      // Assert
      expect(screen.getByRole('alert')).toHaveTextContent('Something failed');
    });

    it('shows success banner when successMessage is provided', async () => {
      // Arrange & Act
      await renderWithRouter(
        <WorkspaceIntegrationsView {...buildModel({ successMessage: 'Connected!' })} />,
      );

      // Assert
      expect(screen.getByText('Connected!')).toBeInTheDocument();
    });
  });
});
