import { useState } from 'react';
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { ContentGenerateView } from '@pages/content-generate/view';
import { createContentGenerateSchema, type ContentGenerateFormData } from '@pages/content-generate/schema';
import type { Content } from '@services/content/types';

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

const MOCK_CONTENT: Content = {
  id: 'content-1',
  workspace_id: 'ws-1',
  status: 'draft',
  title: 'Amazing Summer Sale',
  caption: 'Huge discounts this summer! #sale #fashion',
  content_type: 'single',
  slide_count: null,
  body: null,
  doc_metadata: null,
  failure_code: null,
  images: [],
  similar_contents: [],
  created_at: '2026-01-01T00:00:00Z',
  updated_at: '2026-01-02T00:00:00Z',
};

function ContentGenerateViewWrapper(props: Partial<Parameters<typeof ContentGenerateView>[0]>) {
  const schema = createContentGenerateSchema((key) => key);
  const form = useForm<ContentGenerateFormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      workspace_id: '',
      topic: '',
      content_type: 'single',
      slide_count: 5,
      with_text: true,
      target_keywords: '',
      word_count: 1200,
      objective: 'newsletter',
      include_hero_image: false,
      duration_s: 30,
      storyboard: false,
    },
  });
  const [medium, setMedium] = useState<'visual' | 'textual'>('visual');

  return (
    <ContentGenerateView
      form={form}
      onSubmit={vi.fn(async () => undefined)}
      onBackClick={vi.fn()}
      medium={medium}
      setMedium={setMedium}
      isPending={false}
      isPolling={false}
      isComplete={false}
      hasFailed={false}
      content={undefined}
      error={null}
      saveImageSelection={vi.fn().mockResolvedValue(undefined)}
      selectedWorkspaceId={null}
      isInternalAdmin={false}
      imageModelOptions={[]}
      isSelectorOpen={false}
      ideaTemplate={null}
      openIdeaSelector={vi.fn()}
      closeIdeaSelector={vi.fn()}
      handleIdeaSelect={vi.fn()}
      clearIdeaTemplate={vi.fn()}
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

describe('Component: ContentGenerateView', () => {
  describe('rendering', () => {
    it('renders the topic input', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentGenerateViewWrapper />);

      // Assert
      expect(screen.getByPlaceholderText(/world cup/i)).toBeInTheDocument();
    });

    it('renders the submit button', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentGenerateViewWrapper />);

      // Assert
      expect(screen.getByRole('button', { name: /generate content/i })).toBeInTheDocument();
    });
  });

  describe('loading state', () => {
    it('shows loading text and disables submit button while isPending', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentGenerateViewWrapper isPending={true} />);

      // Assert
      expect(screen.getByText('Loading...')).toBeInTheDocument();
      expect(screen.getByRole('button', { name: /loading/i })).toBeDisabled();
    });

    it('shows polling status indicator while isPolling', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentGenerateViewWrapper isPolling={true} />);

      // Assert
      expect(screen.getByRole('status')).toBeInTheDocument();
    });
  });

  describe('error state', () => {
    it('shows error alert when error prop is set', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentGenerateViewWrapper error="Something went wrong" />);

      // Assert
      expect(screen.getByRole('alert')).toHaveTextContent('Something went wrong');
    });

    it('shows failed alert when hasFailed is true', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentGenerateViewWrapper hasFailed={true} />);

      // Assert
      expect(screen.getByRole('alert')).toBeInTheDocument();
    });

    it('shows the specific message for a known failure_code instead of the generic one', async () => {
      // Arrange
      const failedContent: Content = {
        ...MOCK_CONTENT,
        status: 'failed',
        failure_code: 'GENERATION_PROFILE_MISSING',
      };

      // Act
      await renderWithRouter(
        <ContentGenerateViewWrapper hasFailed={true} content={failedContent} />,
      );

      // Assert
      expect(screen.getByRole('alert')).toHaveTextContent(/Brand DNA/i);
      expect(screen.queryByText('Content generation failed. Please try again.')).not.toBeInTheDocument();
    });

    it('falls back to the generic message for an unknown failure_code', async () => {
      // Arrange
      const failedContent: Content = {
        ...MOCK_CONTENT,
        status: 'failed',
        failure_code: 'SOMETHING_WE_DO_NOT_KNOW_YET',
      };

      // Act
      await renderWithRouter(
        <ContentGenerateViewWrapper hasFailed={true} content={failedContent} />,
      );

      // Assert
      expect(screen.getByRole('alert')).toHaveTextContent('Content generation failed. Please try again.');
    });
  });

  describe('success state', () => {
    it('shows generated title and caption when isComplete is true', async () => {
      // Arrange & Act
      await renderWithRouter(
        <ContentGenerateViewWrapper isComplete={true} content={MOCK_CONTENT} />,
      );

      // Assert
      expect(screen.getByText('Amazing Summer Sale')).toBeInTheDocument();
      expect(screen.getByText('Huge discounts this summer! #sale #fashion')).toBeInTheDocument();
    });

    it('does not show result section when isComplete is false', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentGenerateViewWrapper isComplete={false} />);

      // Assert
      expect(screen.queryByText('Amazing Summer Sale')).not.toBeInTheDocument();
    });
  });

  describe('interactions', () => {
    it('calls onSubmit when form is submitted', async () => {
      // Arrange
      const user = userEvent.setup();
      const onSubmit = vi.fn(async (e?: React.BaseSyntheticEvent) => { e?.preventDefault(); });
      await renderWithRouter(<ContentGenerateViewWrapper onSubmit={onSubmit} />);

      // Act
      await user.click(screen.getByRole('button', { name: /generate content/i }));

      // Assert
      expect(onSubmit).toHaveBeenCalled();
    });
  });

  describe('textual media', () => {
    it('shows blog article fields and hides visual format options when switching to textual', async () => {
      // Arrange
      const user = userEvent.setup();
      await renderWithRouter(<ContentGenerateViewWrapper />);

      // Act
      await user.click(screen.getByRole('button', { name: 'Textual' }));

      // Assert
      expect(screen.getByText('Blog article')).toBeInTheDocument();
      expect(screen.getByPlaceholderText(/specialty coffee/i)).toBeInTheDocument();
      expect(screen.queryByText('Single image')).not.toBeInTheDocument();
    });

    it('does not disable the submit button for the textual medium', async () => {
      // Arrange
      const user = userEvent.setup();
      await renderWithRouter(<ContentGenerateViewWrapper />);

      // Act
      await user.click(screen.getByRole('button', { name: 'Textual' }));

      // Assert
      expect(screen.getByRole('button', { name: /generate content/i })).not.toBeDisabled();
    });
  });

  describe('email campaign format', () => {
    async function switchToEmailCampaign(user: ReturnType<typeof userEvent.setup>) {
      await renderWithRouter(<ContentGenerateViewWrapper />);
      await user.click(screen.getByRole('button', { name: 'Textual' }));
      await user.click(screen.getByRole('button', { name: 'Email campaign' }));
    }

    it('shows objective and hero image fields, hides blog fields', async () => {
      // Arrange
      const user = userEvent.setup();
      await switchToEmailCampaign(user);

      // Assert
      expect(screen.getByText('Objective')).toBeInTheDocument();
      expect(screen.getByText('Generate a hero image')).toBeInTheDocument();
      expect(screen.queryByPlaceholderText(/specialty coffee/i)).not.toBeInTheDocument();
    });

    it('toggles the hero image switch', async () => {
      // Arrange
      const user = userEvent.setup();
      await switchToEmailCampaign(user);
      const toggle = screen.getByRole('switch');

      // Act & Assert
      expect(toggle).toHaveAttribute('aria-checked', 'false');
      await user.click(toggle);
      expect(toggle).toHaveAttribute('aria-checked', 'true');
    });

    it('selects an objective', async () => {
      // Arrange
      const user = userEvent.setup();
      await switchToEmailCampaign(user);

      // Act
      await user.click(screen.getByRole('button', { name: 'Promotion' }));

      // Assert
      expect(screen.getByRole('button', { name: 'Promotion' })).toHaveClass('bg-primary-container');
    });
  });

  describe('video script format', () => {
    async function switchToVideoScript(user: ReturnType<typeof userEvent.setup>) {
      await renderWithRouter(<ContentGenerateViewWrapper />);
      await user.click(screen.getByRole('button', { name: 'Textual' }));
      await user.click(screen.getByRole('button', { name: 'Video script' }));
    }

    it('shows duration and storyboard fields, hides blog fields', async () => {
      // Arrange
      const user = userEvent.setup();
      await switchToVideoScript(user);

      // Assert
      expect(screen.getByText('Duration')).toBeInTheDocument();
      expect(screen.getByText('Generate storyboard (one frame per beat)')).toBeInTheDocument();
      expect(screen.queryByPlaceholderText(/specialty coffee/i)).not.toBeInTheDocument();
    });

    it('selects a duration', async () => {
      // Arrange
      const user = userEvent.setup();
      await switchToVideoScript(user);

      // Act
      await user.click(screen.getByRole('button', { name: '15s' }));

      // Assert
      expect(screen.getByRole('button', { name: '15s' })).toHaveClass('bg-primary-container');
    });

    it('toggles the storyboard switch', async () => {
      // Arrange
      const user = userEvent.setup();
      await switchToVideoScript(user);
      const toggle = screen.getByRole('switch');

      // Act & Assert
      expect(toggle).toHaveAttribute('aria-checked', 'false');
      await user.click(toggle);
      expect(toggle).toHaveAttribute('aria-checked', 'true');
    });
  });
});
