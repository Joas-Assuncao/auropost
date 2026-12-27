import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { WorkspaceDetailsView } from '@pages/workspace-details/view';
import type { WorkspaceDetail } from '@services/workspace/types';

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

const MOCK_WORKSPACE: WorkspaceDetail = {
  id: 'ws-1',
  name: 'Fashion Brand',
  industry: 'fashion',
  organization_id: 'org-1',
  onboarding: {
    business_description: 'We sell clothes',
    products_services: 'Clothing',
    competitors: 'Zara, H&M',
    visual_identity: 'Minimalist',
    voice_tones: ['casual', 'friendly'],
    color_palette: null,
    visual_style: 'editorial',
    approved_vocabulary: null,
    forbidden_terms: null,
    positioning: 'Premium streetwear for young adults',
    ai_generated_fields: null,
    analysis_status: 'done',
    anchor_image_url: null,
    anchor_description: null,
    anchor_status: 'pending',
    logo_url: null,
    logo_description: null,
    logo_status: 'pending',
    personas: [
      {
        id: 'persona-1',
        name: 'Young Adult',
        description: 'Fashion-forward millennials',
        age_range: '20-35',
        preferred_channels: ['instagram'],
        pain_points: ['price sensitivity'],
        is_ai_generated: true,
      },
    ],
  },
};

function WorkspaceDetailsViewWrapper(props: Partial<Parameters<typeof WorkspaceDetailsView>[0]>) {
  return (
    <WorkspaceDetailsView
      workspace={MOCK_WORKSPACE}
      isLoading={false}
      error={null}
      refetchWorkspace={vi.fn()}
      onEditClick={vi.fn()}
      onBackClick={vi.fn()}
      onGenerateContentClick={vi.fn()}
      {...props}
    />
  );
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

describe('Component: WorkspaceDetailsView', () => {
  describe('rendering', () => {
    it('renders workspace name', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceDetailsViewWrapper />);

      // Assert
      expect(screen.getAllByText('Fashion Brand').length).toBeGreaterThan(0);
    });

    it('renders workspace industry', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceDetailsViewWrapper />);

      // Assert
      expect(screen.getAllByText('Fashion').length).toBeGreaterThan(0);
    });

    it('renders onboarding fields when onboarding profile exists', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceDetailsViewWrapper />);

      // Assert
      expect(screen.getByText('We sell clothes')).toBeInTheDocument();
      expect(screen.getByText('Premium streetwear for young adults')).toBeInTheDocument();
    });

    it('renders voice_tones as tags when present', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceDetailsViewWrapper />);

      // Assert
      expect(screen.getByText('casual')).toBeInTheDocument();
      expect(screen.getByText('friendly')).toBeInTheDocument();
    });

    it('renders personas section when personas exist', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceDetailsViewWrapper />);

      // Assert
      expect(screen.getByText('Young Adult')).toBeInTheDocument();
      expect(screen.getByText('Fashion-forward millennials')).toBeInTheDocument();
    });

    it('renders no-onboarding message when onboarding is null', async () => {
      // Arrange & Act
      await renderWithRouter(
        <WorkspaceDetailsViewWrapper workspace={{ ...MOCK_WORKSPACE, onboarding: null }} />,
      );

      // Assert
      expect(screen.queryByText('We sell clothes')).not.toBeInTheDocument();
    });
  });

  describe('loading state', () => {
    it('shows loading indicator when isLoading is true', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceDetailsViewWrapper isLoading={true} workspace={undefined} />);

      // Assert
      expect(screen.getByRole('status')).toBeInTheDocument();
    });
  });

  describe('error state', () => {
    it('shows error alert when error prop is set', async () => {
      // Arrange & Act
      await renderWithRouter(
        <WorkspaceDetailsViewWrapper error={new Error('Not found')} workspace={undefined} />,
      );

      // Assert
      expect(screen.getByRole('alert')).toBeInTheDocument();
    });
  });

  describe('interactions', () => {
    it('calls onEditClick when edit button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onEditClick = vi.fn();
      await renderWithRouter(<WorkspaceDetailsViewWrapper onEditClick={onEditClick} />);

      // Act
      await user.click(screen.getByRole('button', { name: /edit workspace/i }));

      // Assert
      expect(onEditClick).toHaveBeenCalledTimes(1);
    });

    it('calls onBackClick when back button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onBackClick = vi.fn();
      await renderWithRouter(<WorkspaceDetailsViewWrapper onBackClick={onBackClick} />);

      // Act
      await user.click(screen.getByRole('button', { name: /back to workspaces/i }));

      // Assert
      expect(onBackClick).toHaveBeenCalledTimes(1);
    });
  });
});
