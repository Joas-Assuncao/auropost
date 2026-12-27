import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { WorkspaceContentsView } from '@pages/workspace-contents/view';
import type { ContentListItem } from '@services/content/types';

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

const MOCK_CONTENTS: ContentListItem[] = [
  {
    id: 'c-1',
    title: 'Summer Campaign',
    caption_preview: 'Discover our summer collection...',
    status: 'draft',
    thumbnail_url: 'https://example.com/img.jpg',
    created_at: '2026-04-28T10:00:00+00:00',
  },
];

function ContentListViewWrapper(props: Partial<Parameters<typeof WorkspaceContentsView>[0]>) {
  return (
    <WorkspaceContentsView
      contents={MOCK_CONTENTS}
      isLoading={false}
      error={null}
      fetchNextPage={vi.fn()}
      hasNextPage={false}
      isFetchingNextPage={false}
      onContentClick={vi.fn()}
      onGenerateClick={vi.fn()}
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

describe('Component: WorkspaceContentsView', () => {
  describe('rendering', () => {
    it('renders content cards', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentListViewWrapper />);

      // Assert
      expect(screen.getByText('Summer Campaign')).toBeInTheDocument();
    });

    it('renders content thumbnail when available', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentListViewWrapper />);

      // Assert
      expect(screen.getByRole('img', { name: 'Summer Campaign' })).toBeInTheDocument();
    });

    it('renders a typographic cover with the format label for textual content', async () => {
      // Arrange
      const textualContent: ContentListItem[] = [
        {
          id: 'c-2',
          title: 'Reducing SaaS Churn',
          caption_preview: 'Five steps to keep your customers longer',
          status: 'draft',
          thumbnail_url: null,
          content_type: 'blog_article',
          medium: 'textual',
          created_at: '2026-04-28T10:00:00+00:00',
        },
      ];

      // Act
      await renderWithRouter(<ContentListViewWrapper contents={textualContent} />);

      // Assert
      expect(screen.getByText(/artigo|article|artículo/i, { selector: 'span.tracking-widest' })).toBeInTheDocument();
      expect(screen.queryByRole('img', { name: 'Reducing SaaS Churn' })).not.toBeInTheDocument();
    });
  });

  describe('empty state', () => {
    it('renders empty state message when no contents', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentListViewWrapper contents={[]} />);

      // Assert
      expect(screen.queryByText('Summer Campaign')).not.toBeInTheDocument();
    });
  });

  describe('loading state', () => {
    it('shows loading indicator when isLoading is true', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentListViewWrapper isLoading={true} contents={[]} />);

      // Assert
      expect(screen.getByRole('status')).toBeInTheDocument();
    });
  });

  describe('error state', () => {
    it('shows error alert when error prop is set', async () => {
      // Arrange & Act
      await renderWithRouter(
        <ContentListViewWrapper error={new Error('Network error')} contents={[]} />,
      );

      // Assert
      expect(screen.getByRole('alert')).toBeInTheDocument();
    });
  });

  describe('interactions', () => {
    it('calls onContentClick when a content card is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onContentClick = vi.fn();
      await renderWithRouter(<ContentListViewWrapper onContentClick={onContentClick} />);

      // Act
      await user.click(screen.getByRole('button', { name: 'Summer Campaign' }));

      // Assert
      expect(onContentClick).toHaveBeenCalledWith('c-1');
    });

    it('calls onGenerateClick when generate button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onGenerateClick = vi.fn();
      await renderWithRouter(<ContentListViewWrapper onGenerateClick={onGenerateClick} />);

      // Act
      const buttons = screen.getAllByRole('button');
      const generateBtn = buttons.find((b) => b.textContent?.includes('Generate'));
      await user.click(generateBtn!);

      // Assert
      expect(onGenerateClick).toHaveBeenCalledTimes(1);
    });
  });
});
