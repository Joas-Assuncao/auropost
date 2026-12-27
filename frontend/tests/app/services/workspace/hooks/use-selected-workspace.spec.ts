import { renderHook, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { useSelectedWorkspaceProvider } from '@services/workspace/hooks/use-selected-workspace';
import { useWorkspaces } from '@services/workspace/hooks/use-workspaces';
import { tokenStore } from '@services/auth/token-store';
import type { Workspace } from '@services/workspace/types';

vi.mock('@services/workspace/hooks/use-workspaces', () => ({
  useWorkspaces: vi.fn(),
}));

vi.mock('@services/auth/token-store', () => ({
  tokenStore: {
    getSub: vi.fn(),
  },
}));

const navigateMock = vi.fn();

vi.mock('@tanstack/react-router', () => ({
  useNavigate: () => navigateMock,
  useRouterState: () => '/dashboard',
}));

const mockedUseWorkspaces = vi.mocked(useWorkspaces);
const mockedGetSub = vi.mocked(tokenStore.getSub);

const WORKSPACE: Workspace = { id: 'ws-1', name: 'My Brand' } as Workspace;

describe('Hook: useSelectedWorkspaceProvider', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    localStorage.clear();
    mockedGetSub.mockReturnValue('user-a');
  });

  describe('stale selection from another account', () => {
    it('clears the selected id when the current account has no workspaces', async () => {
      // Arrange
      localStorage.setItem('auropost.selectedWorkspaceId:user-a', 'ws-from-other-account');
      mockedUseWorkspaces.mockReturnValue({ workspaces: [], isLoading: false });

      // Act
      const { result } = renderHook(() => useSelectedWorkspaceProvider());

      // Assert
      await waitFor(() => expect(result.current.selectedWorkspaceId).toBeNull());
      expect(localStorage.getItem('auropost.selectedWorkspaceId:user-a')).toBeNull();
    });
  });

  describe('namespacing per user', () => {
    it('does not read a selection stored under a different sub', () => {
      // Arrange
      localStorage.setItem('auropost.selectedWorkspaceId:user-b', 'ws-b');
      mockedUseWorkspaces.mockReturnValue({ workspaces: [WORKSPACE], isLoading: false });

      // Act
      const { result } = renderHook(() => useSelectedWorkspaceProvider());

      // Assert
      expect(result.current.selectedWorkspaceId).not.toBe('ws-b');
    });
  });

  describe('valid stored selection', () => {
    it('keeps the stored id when it matches an existing workspace', async () => {
      // Arrange
      localStorage.setItem('auropost.selectedWorkspaceId:user-a', 'ws-1');
      mockedUseWorkspaces.mockReturnValue({ workspaces: [WORKSPACE], isLoading: false });

      // Act
      const { result } = renderHook(() => useSelectedWorkspaceProvider());

      // Assert
      await waitFor(() => expect(result.current.selectedWorkspaceId).toBe('ws-1'));
    });
  });
});
