import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { ScheduleDetailsView } from '@pages/schedule-details/view';
import type { ScheduleDetail } from '@services/schedule/types';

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

vi.mock('@services/approval/hooks/use-approvers-list', () => ({
  useApproversList: () => ({ approvers: [] }),
}));

vi.mock('@services/approval/hooks/use-approval-history', () => ({
  useApprovalHistory: () => ({ events: [] }),
}));

vi.mock('@services/approval/hooks/use-assign-approvers', () => ({
  useAssignApprovers: () => ({ mutate: vi.fn(), isPending: false }),
}));

vi.mock('@services/approval/hooks/use-create-external-link', () => ({
  useCreateExternalLink: () => ({ mutate: vi.fn(), isPending: false }),
}));

const MOCK_SCHEDULE: ScheduleDetail = {
  id: 's-1',
  content_id: 'c-1',
  workspace_id: 'ws-1',
  content_title: 'Summer Post',
  content_caption: 'Caption text',
  content_status: 'approved',
  thumbnail_url: null,
  platform: 'instagram',
  scheduled_at: '2026-05-10T15:00:00+00:00',
  published_at: null,
  status: 'pending_approval',
};

function Wrapper(props: Partial<Parameters<typeof ScheduleDetailsView>[0]>) {
  return (
    <ScheduleDetailsView
      schedule={MOCK_SCHEDULE}
      isLoading={false}
      canApproveOrReject={true}
      canEdit={true}
      canCancel={true}
      canReactivate={false}
      onReactivate={vi.fn()}
      isActing={false}
      onApprove={vi.fn()}
      onReject={vi.fn()}
      onEditClick={vi.fn()}
      onCancel={vi.fn()}
      onBackClick={vi.fn()}
      scheduleId="s-1"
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

describe('Component: ScheduleDetailsView', () => {
  describe('approve / reject buttons', () => {
    it('shows approve and reject buttons when pending', async () => {
      // Arrange & Act
      await renderWithRouter(<Wrapper />);

      // Assert
      expect(screen.getByRole('button', { name: /^approve$/i })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /^reject$/i })).toBeInTheDocument();
    });

    it('calls onApprove when approve clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onApprove = vi.fn();
      await renderWithRouter(<Wrapper onApprove={onApprove} />);

      // Act
      await user.click(screen.getByRole('button', { name: /^approve$/i }));

      // Assert
      expect(onApprove).toHaveBeenCalledTimes(1);
    });

    it('hides approve when not pending', async () => {
      // Arrange & Act
      await renderWithRouter(<Wrapper canApproveOrReject={false} />);

      // Assert
      expect(screen.queryByRole('button', { name: /^approve$/i })).not.toBeInTheDocument();
    });
  });

  describe('content', () => {
    it('renders schedule title and caption', async () => {
      // Arrange & Act
      await renderWithRouter(<Wrapper />);

      // Assert
      expect(screen.getByText('Summer Post')).toBeInTheDocument();
      expect(screen.getByText('Caption text')).toBeInTheDocument();
    });
  });
});
