import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { createRootRoute, createRouter, RouterProvider, createMemoryHistory } from '@tanstack/react-router';
import { WorkspaceEditView } from '@pages/workspace-edit/view';
import { updateWorkspaceSchema, INDUSTRY_OPTIONS, type WorkspaceEditFormData } from '@pages/workspace-edit/schema';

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

function WorkspaceEditViewWrapper(props: Partial<Parameters<typeof WorkspaceEditView>[0]>) {
  const schema = updateWorkspaceSchema((key) => key);
  const form = useForm<WorkspaceEditFormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: 'My Brand',
      industry: 'fashion',
      business_description: 'desc',
      products_services: '',
      competitors: '',
      visual_identity: '',
    },
  });

  return (
    <WorkspaceEditView
      workspace={undefined}
      isLoading={false}
      form={form}
      onSubmit={vi.fn()}
      isPending={false}
      error={null}
      onCancelClick={vi.fn()}
      INDUSTRY_OPTIONS={INDUSTRY_OPTIONS}
      refetchWorkspace={vi.fn()}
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

describe('Component: WorkspaceEditView', () => {
  describe('rendering', () => {
    it('renders the edit form with name and industry fields', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceEditViewWrapper />);

      // Assert
      expect(screen.getByLabelText('Name')).toBeInTheDocument();
      expect(screen.getByRole('combobox')).toBeInTheDocument();
    });

    it('renders onboarding textarea fields', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceEditViewWrapper />);

      // Assert
      const textareas = screen.getAllByRole('textbox');
      expect(textareas.length).toBeGreaterThan(1);
    });

    it('renders save and cancel buttons', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceEditViewWrapper />);

      // Assert
      expect(screen.getByRole('button', { name: /save changes/i })).toBeInTheDocument();
      const cancelButtons = screen.getAllByRole('button', { name: /cancel/i });
      expect(cancelButtons.length).toBeGreaterThanOrEqual(1);
    });
  });

  describe('loading state', () => {
    it('shows loading spinner when isLoading is true', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceEditViewWrapper isLoading={true} />);

      // Assert
      expect(screen.getByRole('status')).toBeInTheDocument();
    });
  });

  describe('error state', () => {
    it('shows error alert when error prop is set', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceEditViewWrapper error="Something went wrong" />);

      // Assert
      expect(screen.getByRole('alert')).toHaveTextContent('Something went wrong');
    });
  });

  describe('interactions', () => {
    it('calls onCancelClick when cancel button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onCancelClick = vi.fn();
      await renderWithRouter(<WorkspaceEditViewWrapper onCancelClick={onCancelClick} />);

      // Act
      const cancelButtons = screen.getAllByRole('button', { name: /cancel/i });
      await user.click(cancelButtons[cancelButtons.length - 1]);

      // Assert
      expect(onCancelClick).toHaveBeenCalledTimes(1);
    });

    it('disables buttons and inputs while isPending', async () => {
      // Arrange & Act
      await renderWithRouter(<WorkspaceEditViewWrapper isPending={true} />);

      // Assert
      const nameInput = screen.getByLabelText('Name');
      expect(nameInput).toBeDisabled();
    });

    it('calls onSubmit when save button is clicked', async () => {
      // Arrange
      const user = userEvent.setup();
      const onSubmit = vi.fn(async (e?: React.BaseSyntheticEvent) => { e?.preventDefault(); });
      await renderWithRouter(<WorkspaceEditViewWrapper onSubmit={onSubmit} />);

      // Act
      await user.click(screen.getByRole('button', { name: /save changes/i }));

      // Assert
      expect(onSubmit).toHaveBeenCalled();
    });
  });
});
