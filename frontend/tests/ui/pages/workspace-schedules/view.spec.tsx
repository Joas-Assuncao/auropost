import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { WorkspaceSchedulesView } from '@pages/workspace-schedules/view';
import type { ScheduleListItem } from '@services/schedule/types';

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

const MOCK_SCHEDULES: ScheduleListItem[] = [
  {
    id: 's-1',
    content_id: 'c-1',
    content_title: 'Summer Post',
    caption_preview: 'Excited to announce our summer sale',
    thumbnail_url: 'https://example.com/img.jpg',
    platform: 'instagram',
    scheduled_at: '2026-05-10T15:00:00+00:00',
    published_at: null,
    status: 'pending_approval',
  },
];

function Wrapper(props: Partial<Parameters<typeof WorkspaceSchedulesView>[0]>) {
  return (
    <WorkspaceSchedulesView
      schedules={MOCK_SCHEDULES}
      isLoading={false}
      error={null}
      onScheduleClick={vi.fn()}
      onCreateClick={vi.fn()}
      onBackClick={vi.fn()}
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

describe('Component: WorkspaceSchedulesView', () => {
  describe('rendering', () => {
    it('renders schedule items', async () => {
      // Arrange & Act
      await renderWithRouter(<Wrapper />);

      // Assert
      expect(screen.getByText('Summer Post')).toBeInTheDocument();
    });

    it('renders a format glyph instead of a thumbnail for textual content', async () => {
      // Arrange
      const textualSchedule: ScheduleListItem[] = [
        {
          id: 's-2',
          content_id: 'c-2',
          content_title: 'Weekly Newsletter',
          caption_preview: 'This week in product updates',
          thumbnail_url: null,
          content_type: 'email_campaign',
          medium: 'hybrid',
          platform: 'instagram',
          scheduled_at: '2026-05-10T15:00:00+00:00',
          published_at: null,
          status: 'pending_approval',
        },
      ];

      // Act
      await renderWithRouter(<Wrapper schedules={textualSchedule} />);

      // Assert
      expect(screen.getByText('mail')).toBeInTheDocument();
      expect(screen.getByText('Weekly Newsletter')).toBeInTheDocument();
    });

    it('renders empty state when no schedules', async () => {
      // Arrange & Act
      await renderWithRouter(<Wrapper schedules={[]} />);

      // Assert
      expect(screen.queryByText('Summer Post')).not.toBeInTheDocument();
      const buttons = screen.getAllByRole('button', { name: /new schedule/i });
      expect(buttons.length).toBeGreaterThan(0);
    });

    it('renders loading state', async () => {
      // Arrange & Act
      await renderWithRouter(<Wrapper isLoading={true} schedules={[]} />);

      // Assert
      expect(screen.getByRole('status')).toBeInTheDocument();
    });

    it('renders error state', async () => {
      // Arrange & Act
      await renderWithRouter(<Wrapper error={new Error('boom')} schedules={[]} />);

      // Assert
      expect(screen.getByRole('alert')).toBeInTheDocument();
    });
  });

  describe('interactions', () => {
    it('calls onCreateClick when new schedule button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onCreateClick = vi.fn();
      await renderWithRouter(<Wrapper onCreateClick={onCreateClick} />);

      // Act
      await user.click(screen.getByRole('button', { name: /new schedule/i }));

      // Assert
      expect(onCreateClick).toHaveBeenCalledTimes(1);
    });

    it('calls onScheduleClick with schedule id when card is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onScheduleClick = vi.fn();
      await renderWithRouter(<Wrapper onScheduleClick={onScheduleClick} />);

      // Act
      await user.click(screen.getByRole('button', { name: /summer post/i }));

      // Assert
      expect(onScheduleClick).toHaveBeenCalledWith('s-1');
    });
  });
});
