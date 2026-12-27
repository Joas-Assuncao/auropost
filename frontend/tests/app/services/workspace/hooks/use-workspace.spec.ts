import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { ReactNode } from 'react';
import React from 'react';
import { useWorkspace } from '@services/workspace/hooks/use-workspace';
import { workspaceService } from '@services/workspace';
import type { WorkspaceDetail } from '@services/workspace/types';

vi.mock('@services/workspace', () => ({
  workspaceService: {
    list: vi.fn(),
    get: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
  },
}));

const mockedGet = vi.mocked(workspaceService.get);

const MOCK_WORKSPACE_DETAIL: WorkspaceDetail = {
  id: 'ws-1',
  name: 'My Brand',
  industry: 'fashion',
  organization_id: 'org-1',
  onboarding: {
    business_description: 'desc',
    products_services: 'products',
    competitors: 'competitors',
    visual_identity: 'visual',
    voice_tones: null,
    color_palette: null,
    visual_style: null,
    approved_vocabulary: null,
    forbidden_terms: null,
    positioning: null,
    ai_generated_fields: null,
    analysis_status: 'pending',
    personas: [],
    anchor_image_url: null,
    anchor_description: null,
    anchor_status: 'pending',
    logo_url: null,
    logo_description: null,
    logo_status: 'pending',
  },
};

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return React.createElement(QueryClientProvider, { client: queryClient }, children);
  };
}

describe('Hook: useWorkspace', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('successful fetch', () => {
    it('returns workspace data when service resolves', async () => {
      // Arrange
      mockedGet.mockResolvedValue(MOCK_WORKSPACE_DETAIL);
      const { result } = renderHook(() => useWorkspace('ws-1'), { wrapper: createWrapper() });

      // Act & Assert
      await waitFor(() => expect(result.current.isLoading).toBe(false));
      expect(result.current.workspace).toEqual(MOCK_WORKSPACE_DETAIL);
      expect(mockedGet).toHaveBeenCalledWith('ws-1');
    });
  });

  describe('error handling', () => {
    it('exposes error when workspaceService.get rejects', async () => {
      // Arrange
      mockedGet.mockRejectedValue(new Error('Not found'));
      const { result } = renderHook(() => useWorkspace('ws-1'), { wrapper: createWrapper() });

      // Act & Assert
      await waitFor(() => expect(result.current.isLoading).toBe(false));
      expect(result.current.error).toBeTruthy();
    });
  });

  describe('disabled state', () => {
    it('does not fetch when id is empty', async () => {
      // Arrange
      const { result } = renderHook(() => useWorkspace(''), { wrapper: createWrapper() });

      // Assert
      await waitFor(() => expect(result.current.isLoading).toBe(false));
      expect(mockedGet).not.toHaveBeenCalled();
    });
  });
});
