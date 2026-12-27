import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { ContentDetailsView } from '@pages/content-details/view';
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
  id: 'c-1',
  workspace_id: 'ws-1',
  status: 'draft',
  title: 'Summer Campaign',
  caption: 'Discover our new summer collection. Amazing items await you.',
  content_type: 'single',
  slide_count: null,
  body: null,
  doc_metadata: null,
  failure_code: null,
  images: [
    {
      id: 'img-1',
      image_url: 'https://example.com/img.jpg',
      model: 'dalle',
      selected: true,
      slide_index: 0,
      slide_text: null,
    },
  ],
  similar_contents: [],
  created_at: '2026-04-28T10:00:00+00:00',
  updated_at: '2026-04-28T10:00:00+00:00',
};

function ContentDetailsViewWrapper(props: Partial<Parameters<typeof ContentDetailsView>[0]>) {
  return (
    <ContentDetailsView
      content={MOCK_CONTENT}
      isLoading={false}
      hasFailed={false}
      isPolling={false}
      isReady={false}
      canMarkReady={true}
      canSchedule={true}
      canEdit={true}
      isMarkingReady={false}
      isEditing={false}
      editTitle=""
      editCaption=""
      editError={null}
      isSavingEdit={false}
      isRegenPanelOpen={false}
      regenInstructions=""
      regenImageModel=""
      isInternalAdmin={false}
      imageModelOptions={[]}
      regenError={null}
      isRegenerating={false}
      isRetrying={false}
      selectedImages={MOCK_CONTENT.images.filter((i) => i.selected)}
      allImages={MOCK_CONTENT.images}
      selectedSubjectIndex={0}
      markReadyError={null}
      isExporting={false}
      exportError={null}
      onExport={vi.fn()}
      setEditTitle={vi.fn()}
      setEditCaption={vi.fn()}
      setRegenInstructions={vi.fn()}
      setRegenImageModel={vi.fn()}
      onMarkReady={vi.fn()}
      onSelectSubject={vi.fn()}
      onScheduleClick={vi.fn()}
      onRetry={vi.fn()}
      onBackClick={vi.fn()}
      onStartEdit={vi.fn()}
      onCancelEdit={vi.fn()}
      onSaveEdit={vi.fn()}
      isSavingImages={false}
      saveImageSelection={vi.fn().mockResolvedValue(undefined)}
      onOpenRegenPanel={vi.fn()}
      onCancelRegen={vi.fn()}
      onRegenerateImages={vi.fn()}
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

describe('Component: ContentDetailsView', () => {
  describe('rendering', () => {
    it('renders content title and caption', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper />);

      // Assert
      expect(screen.getByText('Summer Campaign')).toBeInTheDocument();
      expect(screen.getByText(/discover our new summer collection/i)).toBeInTheDocument();
    });

    it('renders images', async () => {
      // Arrange & Act
      const { container } = await renderWithRouter(<ContentDetailsViewWrapper />);

      // Assert
      const img = container.querySelector('img[src="https://example.com/img.jpg"]');
      expect(img).not.toBeNull();
    });
  });

  describe('mark ready button', () => {
    it('shows mark ready button when canMarkReady is true', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper canMarkReady={true} />);

      // Assert
      expect(screen.getByRole('button', { name: /mark as ready/i })).toBeInTheDocument();
    });

    it('hides mark ready button when content is already ready', async () => {
      // Arrange & Act
      await renderWithRouter(
        <ContentDetailsViewWrapper canMarkReady={false} isReady={true} />,
      );

      // Assert
      expect(screen.queryByRole('button', { name: /mark as ready/i })).not.toBeInTheDocument();
    });

    it('shows ready badge when content is ready', async () => {
      // Arrange & Act
      await renderWithRouter(
        <ContentDetailsViewWrapper canMarkReady={false} isReady={true} />,
      );

      // Assert
      expect(screen.getByText(/^ready$/i)).toBeInTheDocument();
    });

    it('calls onMarkReady when mark ready button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onMarkReady = vi.fn();
      await renderWithRouter(<ContentDetailsViewWrapper onMarkReady={onMarkReady} />);

      // Act
      await user.click(screen.getByRole('button', { name: /mark as ready/i }));

      // Assert
      expect(onMarkReady).toHaveBeenCalledTimes(1);
    });
  });

  describe('regenerate button', () => {
    it('shows retry button when hasFailed is true', async () => {
      // Arrange & Act
      await renderWithRouter(
        <ContentDetailsViewWrapper hasFailed={true} canMarkReady={false} />,
      );

      // Assert
      expect(screen.getByRole('button', { name: /try again/i })).toBeInTheDocument();
    });

    it('calls onRetry when retry button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onRetry = vi.fn();
      await renderWithRouter(
        <ContentDetailsViewWrapper hasFailed={true} canMarkReady={false} onRetry={onRetry} />,
      );

      // Act
      await user.click(screen.getByRole('button', { name: /try again/i }));

      // Assert
      expect(onRetry).toHaveBeenCalledTimes(1);
    });
  });

  describe('regenerate images', () => {
    it('shows the regenerate images button when editing is allowed', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper canEdit={true} isEditing={false} />);

      // Assert
      expect(
        screen.getByRole('button', { name: /regenerate images/i }),
      ).toBeInTheDocument();
    });

    it('calls onOpenRegenPanel when the regenerate images button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onOpenRegenPanel = vi.fn();
      await renderWithRouter(
        <ContentDetailsViewWrapper onOpenRegenPanel={onOpenRegenPanel} />,
      );

      // Act
      await user.click(screen.getByRole('button', { name: /regenerate images/i }));

      // Assert
      expect(onOpenRegenPanel).toHaveBeenCalledTimes(1);
    });

    it('shows the instructions field and calls onRegenerateImages when panel is open', async () => {
      // Arrange
      const user = userEvent.setup();
      const onRegenerateImages = vi.fn();
      await renderWithRouter(
        <ContentDetailsViewWrapper
          isRegenPanelOpen={true}
          onRegenerateImages={onRegenerateImages}
        />,
      );

      // Act
      await user.click(screen.getByRole('button', { name: /^regenerate$/i }));

      // Assert
      expect(screen.getByLabelText(/adjustment/i)).toBeInTheDocument();
      expect(onRegenerateImages).toHaveBeenCalledTimes(1);
    });
  });

  describe('loading state', () => {
    it('shows loading when isLoading is true', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper isLoading={true} content={undefined} />);

      // Assert
      expect(screen.getByRole('status')).toBeInTheDocument();
    });

    it('shows polling indicator when content is generating', async () => {
      // Arrange & Act
      await renderWithRouter(
        <ContentDetailsViewWrapper
          isPolling={true}
          content={{ ...MOCK_CONTENT, status: 'generating' }}
        />,
      );

      // Assert
      expect(screen.getByRole('status')).toBeInTheDocument();
    });
  });

  describe('blog article', () => {
    const BLOG_CONTENT: Content = {
      ...MOCK_CONTENT,
      content_type: 'blog_article',
      caption: 'A short excerpt of the article.',
      body: '## Introduction\n\nThis is the article body.',
      images: [],
      doc_metadata: {
        slug: 'my-article',
        seo: {
          score: 72,
          issues: [{ severity: 'warning', code: 'meta_too_short', message: 'Meta description is too short.' }],
        },
      },
    };

    it('renders the markdown body', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper content={BLOG_CONTENT} />);

      // Assert
      expect(screen.getByRole('heading', { level: 2, name: 'Introduction' })).toBeInTheDocument();
      expect(screen.getByText('This is the article body.')).toBeInTheDocument();
    });

    it('renders the excerpt instead of the caption label', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper content={BLOG_CONTENT} />);

      // Assert
      expect(screen.getByText('Excerpt')).toBeInTheDocument();
      expect(screen.queryByText('Caption')).not.toBeInTheDocument();
    });

    it('renders the SEO score and issues', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper content={BLOG_CONTENT} />);

      // Assert
      expect(screen.getByText('72')).toBeInTheDocument();
      expect(screen.getByText('Meta description is too short.')).toBeInTheDocument();
    });

    it('calls onExport with the chosen format when an export button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onExport = vi.fn();
      await renderWithRouter(<ContentDetailsViewWrapper content={BLOG_CONTENT} onExport={onExport} />);

      // Act
      await user.click(screen.getByRole('button', { name: 'Markdown' }));

      // Assert
      expect(onExport).toHaveBeenCalledWith('md');
    });

    it('shows an error message when exportError is set', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper content={BLOG_CONTENT} exportError="export_failed" />);

      // Assert
      expect(screen.getByText('Could not export the content. Please try again.')).toBeInTheDocument();
    });
  });

  describe('email campaign', () => {
    const EMAIL_CONTENT: Content = {
      ...MOCK_CONTENT,
      content_type: 'email_campaign',
      title: 'Novidades da semana',
      caption: 'Coisas boas te esperam.',
      body: '# Novidades da semana\n\nCorpo em markdown.',
      images: [],
      doc_metadata: {
        subject: 'Novidades da semana',
        subject_variants: ['Vem conferir!', 'Não perca essa'],
        preheader: 'Coisas boas te esperam.',
        html: '<html><body><h1>Novidades</h1></body></html>',
      },
    };

    it('renders the subject variants', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper content={EMAIL_CONTENT} />);

      // Assert
      expect(screen.getByRole('button', { name: 'Novidades da semana' })).toBeInTheDocument();
      expect(screen.getByText('Vem conferir!')).toBeInTheDocument();
      expect(screen.getByText('Não perca essa')).toBeInTheDocument();
    });

    it('calls onSelectSubject when a variant is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onSelectSubject = vi.fn();
      await renderWithRouter(
        <ContentDetailsViewWrapper content={EMAIL_CONTENT} onSelectSubject={onSelectSubject} />,
      );

      // Act
      await user.click(screen.getByText('Vem conferir!'));

      // Assert
      expect(onSelectSubject).toHaveBeenCalledWith(1);
    });

    it('shows only the final subject with no selector once variants are cleared', async () => {
      // Arrange
      const READY_EMAIL_CONTENT: Content = {
        ...EMAIL_CONTENT,
        status: 'ready',
        doc_metadata: {
          ...EMAIL_CONTENT.doc_metadata,
          subject: 'Vem conferir!',
          subject_variants: [],
        },
      };

      // Act
      await renderWithRouter(
        <ContentDetailsViewWrapper content={READY_EMAIL_CONTENT} isReady={true} canMarkReady={false} />,
      );

      // Assert
      expect(screen.getByText('Vem conferir!')).toBeInTheDocument();
      expect(screen.queryByRole('button', { name: 'Vem conferir!' })).not.toBeInTheDocument();
      expect(screen.queryByText('Não perca essa')).not.toBeInTheDocument();
    });

    it('keeps the subject selector visible while editing an already-ready campaign', async () => {
      // Arrange
      const STUCK_READY_EMAIL_CONTENT: Content = { ...EMAIL_CONTENT, status: 'ready' };

      // Act
      await renderWithRouter(
        <ContentDetailsViewWrapper
          content={STUCK_READY_EMAIL_CONTENT}
          isReady={true}
          canMarkReady={false}
          isEditing={true}
        />,
      );

      // Assert
      expect(screen.getByRole('button', { name: 'Novidades da semana' })).toBeInTheDocument();
      expect(screen.getByRole('button', { name: 'Vem conferir!' })).toBeInTheDocument();
    });

    it('renders the email preview iframe', async () => {
      // Arrange & Act
      const { container } = await renderWithRouter(<ContentDetailsViewWrapper content={EMAIL_CONTENT} />);

      // Assert
      const iframe = container.querySelector('iframe');
      expect(iframe?.getAttribute('srcdoc')).toBe('<html><body><h1>Novidades</h1></body></html>');
    });

    it('does not show the generic caption block', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper content={EMAIL_CONTENT} />);

      // Assert
      expect(screen.queryByText('Caption')).not.toBeInTheDocument();
    });

    it('calls onExport when an export button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onExport = vi.fn();
      await renderWithRouter(<ContentDetailsViewWrapper content={EMAIL_CONTENT} onExport={onExport} />);

      // Act
      await user.click(screen.getByRole('button', { name: 'HTML' }));

      // Assert
      expect(onExport).toHaveBeenCalledWith('html');
    });

    it('renders the copy actions section', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper content={EMAIL_CONTENT} />);

      // Assert
      expect(screen.getByText('Copy formatted email')).toBeInTheDocument();
      expect(screen.getByText('Copy HTML code')).toBeInTheDocument();
      expect(screen.getByText('Copy subject line')).toBeInTheDocument();
      expect(screen.getByText('Copy plain text')).toBeInTheDocument();
    });

    it('does not offer markdown or text downloads for email', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper content={EMAIL_CONTENT} />);

      // Assert
      expect(screen.queryByRole('button', { name: 'Markdown' })).not.toBeInTheDocument();
      expect(screen.queryByRole('button', { name: 'Text' })).not.toBeInTheDocument();
    });
  });

  describe('video script', () => {
    const VIDEO_CONTENT: Content = {
      ...MOCK_CONTENT,
      content_type: 'video_script',
      title: 'Você está fazendo café errado.',
      caption: 'Salva esse vídeo!',
      body: '# Você está fazendo café errado.\n\nRoteiro em markdown.',
      images: [],
      doc_metadata: {
        hook: 'Você está fazendo café errado.',
        concept: 'Mostrar o erro mais comum ao preparar café coado.',
        duration_s: 30,
        beats: [
          {
            index: 0,
            start_s: 0,
            end_s: 15,
            voiceover: 'A maioria erra na moagem.',
            on_screen_text: 'Erro #1',
            shot_direction: 'Close-up no moedor de café',
            b_roll: 'Grãos caindo',
          },
          {
            index: 1,
            start_s: 15,
            end_s: 30,
            voiceover: 'Ajuste a moagem pro seu método.',
            on_screen_text: 'A solução',
            shot_direction: 'Mãos ajustando o moedor',
            b_roll: '',
          },
        ],
        cta: { label: 'Salva esse vídeo', url_placeholder: 'https://example.com' },
        hashtags: ['cafe', 'coffeetips'],
        audio_suggestion: 'Beat eletrônico suave e crescente',
      },
    };

    it('renders the beat timeline with timecodes', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper content={VIDEO_CONTENT} />);

      // Assert
      expect(screen.getByText('00:00–00:15')).toBeInTheDocument();
      expect(screen.getByText('00:15–00:30')).toBeInTheDocument();
      expect(screen.getByText('Erro #1')).toBeInTheDocument();
      expect(screen.getByText('A solução')).toBeInTheDocument();
    });

    it('renders cta, hashtags and audio suggestion', async () => {
      // Arrange & Act
      await renderWithRouter(<ContentDetailsViewWrapper content={VIDEO_CONTENT} />);

      // Assert
      expect(screen.getAllByText(/Salva esse vídeo/).length).toBeGreaterThan(0);
      expect(screen.getByText('#cafe #coffeetips')).toBeInTheDocument();
      expect(screen.getByText('Beat eletrônico suave e crescente', { exact: false })).toBeInTheDocument();
    });

    it('calls onExport with md/txt formats and offers no html export', async () => {
      // Arrange
      const user = userEvent.setup();
      const onExport = vi.fn();
      await renderWithRouter(<ContentDetailsViewWrapper content={VIDEO_CONTENT} onExport={onExport} />);

      // Act
      await user.click(screen.getByRole('button', { name: 'Markdown' }));

      // Assert
      expect(onExport).toHaveBeenCalledWith('md');
      expect(screen.queryByRole('button', { name: 'HTML' })).not.toBeInTheDocument();
    });

    it('renders storyboard frames using the ordered carousel layout', async () => {
      // Arrange
      const frames = [
        {
          id: 'frame-1',
          image_url: 'https://example.com/frame-1.jpg',
          model: 'dalle',
          selected: true,
          slide_index: 0,
          slide_text: 'Erro #1',
        },
      ];
      const STORYBOARD_CONTENT: Content = { ...VIDEO_CONTENT, images: frames };

      // Act
      const { container } = await renderWithRouter(
        <ContentDetailsViewWrapper
          content={STORYBOARD_CONTENT}
          allImages={frames}
          selectedImages={frames}
        />,
      );

      // Assert
      const img = container.querySelector('img[src="https://example.com/frame-1.jpg"]');
      expect(img).not.toBeNull();
    });
  });
});
