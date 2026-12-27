import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render } from '@testing-library/react';
import { Sidebar } from '@components/layout/sidebar';

const mockSetSelectedWorkspaceId = vi.fn();
const mockLogout = vi.fn();

const WORKSPACE_A = { id: 'ws-1', name: 'Auropost', industry: 'tech', organization_id: 'org-1' };
const WORKSPACE_B = { id: 'ws-2', name: 'Kivo chat', industry: 'saas', organization_id: 'org-1' };

vi.mock('@services/auth/hooks/use-auth', () => ({
  useAuth: () => ({ user: { email: 'user@example.com', sub: 'sub-1' } }),
}));

vi.mock('@services/auth/hooks/use-logout', () => ({
  useLogoutMutation: () => ({ logout: mockLogout, isPending: false }),
}));

vi.mock('@services/workspace/hooks/use-selected-workspace', () => ({
  useSelectedWorkspace: vi.fn(),
}));

vi.mock('@services/workspace/hooks/use-workspace', () => ({
  useWorkspace: vi.fn(),
}));

vi.mock('@services/tour/tour-context', () => ({
  useTourContext: () => ({ isActive: false, currentStep: undefined }),
}));

vi.mock('@components/layout/sidebar/view', () => ({
  SidebarView: (props: Record<string, unknown>) => (
    <div data-testid="sidebar-view">
      <span data-testid="user-name">{props.userName as string}</span>
      <span data-testid="logo-url">{props.logoUrl as string}</span>
      <span data-testid="user-initials">{props.userInitials as string}</span>
    </div>
  ),
}));

import { useSelectedWorkspace } from '@services/workspace/hooks/use-selected-workspace';
import { useWorkspace } from '@services/workspace/hooks/use-workspace';

describe('Component: Sidebar', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('workspace name in profile card', () => {
    it('shows the name of the selected workspace', () => {
      vi.mocked(useSelectedWorkspace).mockReturnValue({
        selectedWorkspaceId: 'ws-1',
        setSelectedWorkspaceId: mockSetSelectedWorkspaceId,
        workspaces: [WORKSPACE_A, WORKSPACE_B],
        isLoading: false,
      });
      vi.mocked(useWorkspace).mockReturnValue({
        workspace: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      });

      const { getByTestId } = render(<Sidebar isOpen onClose={vi.fn()} />);

      expect(getByTestId('user-name').textContent).toBe('Auropost');
    });

    it('shows the other workspace name when selection changes', () => {
      vi.mocked(useSelectedWorkspace).mockReturnValue({
        selectedWorkspaceId: 'ws-2',
        setSelectedWorkspaceId: mockSetSelectedWorkspaceId,
        workspaces: [WORKSPACE_A, WORKSPACE_B],
        isLoading: false,
      });
      vi.mocked(useWorkspace).mockReturnValue({
        workspace: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      });

      const { getByTestId } = render(<Sidebar isOpen onClose={vi.fn()} />);

      expect(getByTestId('user-name').textContent).toBe('Kivo chat');
    });

    it('falls back to email username when no workspace matches', () => {
      vi.mocked(useSelectedWorkspace).mockReturnValue({
        selectedWorkspaceId: null,
        setSelectedWorkspaceId: mockSetSelectedWorkspaceId,
        workspaces: [],
        isLoading: false,
      });
      vi.mocked(useWorkspace).mockReturnValue({
        workspace: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      });

      const { getByTestId } = render(<Sidebar isOpen onClose={vi.fn()} />);

      expect(getByTestId('user-name').textContent).toBe('user');
    });
  });

  describe('logo in profile card', () => {
    it('shows logo_url from the selected workspace onboarding profile', () => {
      vi.mocked(useSelectedWorkspace).mockReturnValue({
        selectedWorkspaceId: 'ws-1',
        setSelectedWorkspaceId: mockSetSelectedWorkspaceId,
        workspaces: [WORKSPACE_A],
        isLoading: false,
      });
      vi.mocked(useWorkspace).mockReturnValue({
        workspace: {
          ...WORKSPACE_A,
          onboarding: {
            logo_url: 'https://cdn.example.com/logo.png',
            logo_description: null,
            logo_status: 'done',
            business_description: '',
            products_services: '',
            competitors: '',
            visual_identity: '',
            voice_tones: null,
            color_palette: null,
            visual_style: null,
            approved_vocabulary: null,
            forbidden_terms: null,
            positioning: null,
            ai_generated_fields: null,
            analysis_status: 'done',
            personas: [],
            anchor_image_url: null,
            anchor_description: null,
            anchor_status: 'done',
          },
        },
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      });

      const { getByTestId } = render(<Sidebar isOpen onClose={vi.fn()} />);

      expect(getByTestId('logo-url').textContent).toBe('https://cdn.example.com/logo.png');
    });

    it('passes null logoUrl when workspace has no onboarding logo', () => {
      vi.mocked(useSelectedWorkspace).mockReturnValue({
        selectedWorkspaceId: 'ws-1',
        setSelectedWorkspaceId: mockSetSelectedWorkspaceId,
        workspaces: [WORKSPACE_A],
        isLoading: false,
      });
      vi.mocked(useWorkspace).mockReturnValue({
        workspace: {
          ...WORKSPACE_A,
          onboarding: null,
        },
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      });

      const { getByTestId } = render(<Sidebar isOpen onClose={vi.fn()} />);

      expect(getByTestId('logo-url').textContent).toBe('');
    });

    it('passes correct user initials derived from email', () => {
      vi.mocked(useSelectedWorkspace).mockReturnValue({
        selectedWorkspaceId: 'ws-1',
        setSelectedWorkspaceId: mockSetSelectedWorkspaceId,
        workspaces: [WORKSPACE_A],
        isLoading: false,
      });
      vi.mocked(useWorkspace).mockReturnValue({
        workspace: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      });

      const { getByTestId } = render(<Sidebar isOpen onClose={vi.fn()} />);

      expect(getByTestId('user-initials').textContent).toBe('U');
    });
  });
});
