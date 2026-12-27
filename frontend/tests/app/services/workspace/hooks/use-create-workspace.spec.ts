import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { ReactNode } from 'react';
import React from 'react';
import { useCreateWorkspace } from '@services/workspace/hooks/use-create-workspace';
import { workspaceService } from '@services/workspace';
import type { Workspace } from '@services/workspace/types';

vi.mock('@services/workspace', () => ({
  workspaceService: {
    list: vi.fn(),
    create: vi.fn(),
  },
}));

const mockedCreate = vi.mocked(workspaceService.create);

const MOCK_WORKSPACE: Workspace = {
  id: 'ws-1',
  name: 'My Brand',
  industry: 'fashion',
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

describe('Hook: useCreateWorkspace', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('successful creation', () => {
    it('calls workspaceService.create with the provided input', async () => {
      // Arrange
      mockedCreate.mockResolvedValue(MOCK_WORKSPACE);
      const { result } = renderHook(() => useCreateWorkspace(), { wrapper: createWrapper() });

      // Act
      await result.current.create({ name: 'My Brand', industry: 'fashion' });

      // Assert
      expect(mockedCreate).toHaveBeenCalledWith({ name: 'My Brand', industry: 'fashion' });
    });

    it('returns isPending true while mutation is in flight', async () => {
      // Arrange
      let resolve!: (v: Workspace) => void;
      mockedCreate.mockReturnValue(new Promise<Workspace>((res) => { resolve = res; }));
      const { result } = renderHook(() => useCreateWorkspace(), { wrapper: createWrapper() });

      // Act
      result.current.create({ name: 'My Brand', industry: 'fashion' });
      await waitFor(() => expect(result.current.isPending).toBe(true));

      resolve(MOCK_WORKSPACE);
      await waitFor(() => expect(result.current.isPending).toBe(false));
    });
  });

  describe('error handling', () => {
    it('exposes error when workspaceService.create rejects', async () => {
      // Arrange
      mockedCreate.mockRejectedValue(new Error('Network error'));
      const { result } = renderHook(() => useCreateWorkspace(), { wrapper: createWrapper() });

      // Act
      await result.current.create({ name: 'My Brand', industry: 'fashion' }).catch(() => undefined);

      // Assert
      await waitFor(() => expect(result.current.error).toBeTruthy());
    });
  });
});
