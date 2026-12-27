import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { ReactNode } from 'react';
import React from 'react';
import { useUpdateWorkspace } from '@services/workspace/hooks/use-update-workspace';
import { workspaceService } from '@services/workspace';
import type { Workspace } from '@services/workspace/types';

vi.mock('@services/workspace', () => ({
  workspaceService: {
    list: vi.fn(),
    get: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
  },
}));

const mockedUpdate = vi.mocked(workspaceService.update);

const MOCK_WORKSPACE: Workspace = {
  id: 'ws-1',
  name: 'Updated Brand',
  industry: 'technology',
  organization_id: 'org-1',
};

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return React.createElement(QueryClientProvider, { client: queryClient }, children);
  };
}

describe('Hook: useUpdateWorkspace', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('successful update', () => {
    it('calls workspaceService.update with workspace id and input', async () => {
      // Arrange
      mockedUpdate.mockResolvedValue(MOCK_WORKSPACE);
      const { result } = renderHook(() => useUpdateWorkspace('ws-1'), { wrapper: createWrapper() });

      // Act
      await result.current.update({ name: 'Updated Brand', industry: 'technology' });

      // Assert
      expect(mockedUpdate).toHaveBeenCalledWith('ws-1', { name: 'Updated Brand', industry: 'technology' });
    });

    it('returns isPending true while mutation is in flight', async () => {
      // Arrange
      let resolve!: (v: Workspace) => void;
      mockedUpdate.mockReturnValue(new Promise<Workspace>((res) => { resolve = res; }));
      const { result } = renderHook(() => useUpdateWorkspace('ws-1'), { wrapper: createWrapper() });

      // Act
      result.current.update({ name: 'Updated Brand' });
      await waitFor(() => expect(result.current.isPending).toBe(true));

      resolve(MOCK_WORKSPACE);
      await waitFor(() => expect(result.current.isPending).toBe(false));
    });
  });

  describe('error handling', () => {
    it('exposes error when workspaceService.update rejects', async () => {
      // Arrange
      mockedUpdate.mockRejectedValue(new Error('Forbidden'));
      const { result } = renderHook(() => useUpdateWorkspace('ws-1'), { wrapper: createWrapper() });

      // Act
      await result.current.update({ name: 'Updated Brand' }).catch(() => undefined);

      // Assert
      await waitFor(() => expect(result.current.error).toBeTruthy());
    });
  });
});
