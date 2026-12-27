import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { DashboardView } from '@pages/dashboard/view';
import type { DashboardModel } from '@pages/dashboard/model';

vi.mock('@services/auth/hooks/use-auth', () => ({
  useAuth: () => ({ user: { email: 'john.doe@company.com' } }),
}));

vi.mock('@services/workspace/hooks/use-selected-workspace', () => ({
  useSelectedWorkspace: () => ({
    selectedWorkspaceId: 'workspace-1',
    setSelectedWorkspaceId: vi.fn(),
    workspaces: [],
    isLoading: false,
  }),
}));

vi.mock('@services/onboarding/hooks/use-onboarding-status', () => ({
  useOnboardingStatus: () => ({ status: null, isLoading: false }),
}));

vi.mock('@components/layout/sidebar', () => ({
  Sidebar: () => null,
}));

const MOCK_PROPS: DashboardModel = {
  companyName: 'Company',
  quota: {
    used: 8,
    quota: 12,
    remaining: 4,
    period_start: '2026-06-01',
    period_end: '2026-06-30',
    is_trial: false,
    is_blocked: false,
  },
  quotaResetDays: 8,
  quotaLoading: false,
  recentDrafts: [
    {
      id: 'draft-1',
      title: 'SaaS Benefits Guide',
      caption_preview: 'Carousel post about SaaS benefits',
      status: 'draft',
      thumbnail_url: 'https://example.com/image1.jpg',
      created_at: '2026-06-10T10:00:00Z',
    },
    {
      id: 'draft-2',
      title: 'Future of AI Devs',
      caption_preview: 'Thought leadership article',
      status: 'draft',
      thumbnail_url: 'https://example.com/image2.jpg',
      created_at: '2026-06-09T10:00:00Z',
    },
  ],
  contentsLoading: false,
  pendingApprovals: [
    {
      id: 'schedule-1',
      content_id: 'draft-1',
      content_title: 'Case Study: Cloud Migration',
      caption_preview: 'Case study about a large cloud migration project',
      thumbnail_url: null,
      platform: 'instagram',
      scheduled_at: null,
      published_at: null,
      status: 'pending_approval',
    },
  ],
  schedulesLoading: false,
  nextScheduledPost: {
    id: 'schedule-2',
    content_id: 'draft-2',
    content_title: 'Weekly Newsletter #42',
    caption_preview: 'Weekly roundup of product updates and news',
    thumbnail_url: 'https://example.com/newsletter.jpg',
    platform: 'linkedin',
    scheduled_at: '2026-06-20T10:00:00Z',
    published_at: null,
    status: 'scheduled',
  },
  readyPlan: {
    id: 'plan-1',
    workspace_id: 'workspace-1',
    period_start: '2026-06-01',
    period_end: '2026-06-30',
    status: 'ready',
    title: 'June content plan',
    summary: null,
    planned_count: 10,
    seen_at: null,
    created_at: '2026-06-01T10:00:00Z',
  },
  plansLoading: false,
  workspaceId: 'workspace-1',
  isOnboardingPending: false,
  hasReconnectRequired: false,
};

async function renderWithRouter(ui: React.ReactElement) {
  const rootRoute = createRootRoute({ component: () => <>{ui}</> });
  const router = createRouter({ routeTree: rootRoute, history: createMemoryHistory() });
  await router.load();
  return render(<RouterProvider router={router} />);
}

describe('Component: DashboardView', () => {
  describe('rendering', () => {
    it('renders the welcome heading with company name', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByRole('heading', { level: 2 })).toBeInTheDocument();
      expect(screen.getByText('Company')).toBeInTheDocument();
    });

    it('renders the main content region', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByRole('main')).toBeInTheDocument();
    });

    it('renders the page header section', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByRole('region', { name: 'Page header' })).toBeInTheDocument();
    });
  });

  describe('package card', () => {
    it('renders the package card title', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByText('My Package')).toBeInTheDocument();
    });

    it('renders usage count and total', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByText('8')).toBeInTheDocument();
      expect(screen.getByText(/\/ 12/)).toBeInTheDocument();
    });

    it('renders the progress bar with correct aria attributes', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      const progressBar = screen.getByRole('progressbar');
      expect(progressBar).toHaveAttribute('aria-valuenow', '8');
      expect(progressBar).toHaveAttribute('aria-valuemax', '12');
    });

    it('renders the reset countdown', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByText('Next reset in 8 days')).toBeInTheDocument();
    });
  });

  describe('recent drafts section', () => {
    it('renders the recent drafts heading', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByRole('heading', { name: 'Recent Drafts' })).toBeInTheDocument();
    });

    it('renders a card for each draft', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByText('SaaS Benefits Guide')).toBeInTheDocument();
      expect(screen.getByText('Future of AI Devs')).toBeInTheDocument();
    });

    it('renders an empty state when there are no drafts', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} recentDrafts={[]} />);

      expect(screen.getByText('No drafts here yet.')).toBeInTheDocument();
    });
  });

  describe('next scheduled post', () => {
    it('renders the next post heading', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByRole('heading', { name: 'Next Scheduled Post' })).toBeInTheDocument();
    });

    it('renders the scheduled post title and platform', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByText('Weekly Newsletter #42')).toBeInTheDocument();
      expect(screen.getByText('linkedin')).toBeInTheDocument();
    });

    it('renders an empty state when there is no next post', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} nextScheduledPost={null} />);

      expect(screen.getByText('No posts scheduled yet.')).toBeInTheDocument();
    });
  });

  describe('pending approvals section', () => {
    it('renders the pending approvals heading', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByText('Pending Approval')).toBeInTheDocument();
    });

    it('renders an item for each pending approval', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByText('Case Study: Cloud Migration')).toBeInTheDocument();
    });

    it('renders an empty state when there are no pending approvals', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} pendingApprovals={[]} />);

      expect(screen.getByText('No schedules awaiting approval.')).toBeInTheDocument();
    });
  });

  describe('onboarding pending banner', () => {
    it('does not render the banner when onboarding is completed', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} isOnboardingPending={false} />);

      expect(screen.queryByText('Finish workspace onboarding')).not.toBeInTheDocument();
    });

    it('renders a CTA to resume onboarding when it is pending', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} isOnboardingPending={true} />);

      expect(screen.getByText("Your onboarding isn't finished yet")).toBeInTheDocument();
      expect(screen.getByRole('link', { name: 'Finish workspace onboarding' })).toHaveAttribute(
        'href',
        '/onboarding',
      );
    });
  });

  describe('reconnect required banner', () => {
    it('does not render when no account needs reconnecting', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} hasReconnectRequired={false} />);

      expect(screen.queryByText('View connected channels')).not.toBeInTheDocument();
    });

    it('renders a CTA to integrations when an account needs reconnecting', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} hasReconnectRequired={true} />);

      expect(screen.getByText('Reconnect an account to keep measuring results')).toBeInTheDocument();
      expect(screen.getByRole('link', { name: 'View connected channels' })).toHaveAttribute(
        'href',
        '/workspaces/workspace-1/integrations',
      );
    });

    it('does not render alongside the onboarding-pending banner', async () => {
      await renderWithRouter(
        <DashboardView {...MOCK_PROPS} isOnboardingPending={true} hasReconnectRequired={true} />,
      );

      expect(screen.queryByText('View connected channels')).not.toBeInTheDocument();
    });
  });

  describe('plan ready section', () => {
    it('renders the planning heading', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByText('Planning')).toBeInTheDocument();
    });

    it('renders the ready plan title and item count', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} />);

      expect(screen.getByText('June content plan')).toBeInTheDocument();
      expect(screen.getByText('10 planned items')).toBeInTheDocument();
    });

    it('renders an empty state when there is no ready plan', async () => {
      await renderWithRouter(<DashboardView {...MOCK_PROPS} readyPlan={null} />);

      expect(screen.getByText('No plan ready for approval.')).toBeInTheDocument();
    });
  });
});
