import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { ReactNode } from 'react';
import React from 'react';
import { useContent } from '@services/content/hooks/use-content';
import { contentService } from '@services/content';
import type { Content } from '@services/content/types';

vi.mock('@services/content', () => ({
  contentService: {
    getContent: vi.fn(),
  },
}));

const mockedGetContent = vi.mocked(contentService.getContent);

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return React.createElement(QueryClientProvider, { client: queryClient }, children);
  };
}

function makeContent(status: Content['status']): Content {
  return {
    id: 'content-123',
    workspace_id: 'ws-456',
    status,
    title: 'Test Title',
    caption: 'Test caption #test',
    content_type: 'single',
    slide_count: null,
    body: null,
    doc_metadata: null,
    failure_code: null,
    images: [],
    similar_contents: [],
    created_at: '2026-01-01T00:00:00Z',
    updated_at: '2026-01-01T00:00:00Z',
  };
}

describe('Hook: useContent', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('disabled state', () => {
    it('does not fetch when contentId is undefined', () => {
      // Arrange & Act
      renderHook(() => useContent(undefined), { wrapper: createWrapper() });

      // Assert
      expect(mockedGetContent).not.toHaveBeenCalled();
    });
  });

  describe('polling behavior', () => {
    it('returns isPolling true when status is generating', async () => {
      // Arrange
      mockedGetContent.mockResolvedValue(makeContent('generating'));

      // Act
      const { result } = renderHook(() => useContent('content-123'), {
        wrapper: createWrapper(),
      });

      await waitFor(() => expect(result.current.content).toBeDefined());

      // Assert
      expect(result.current.isPolling).toBe(true);
      expect(result.current.isComplete).toBe(false);
      expect(result.current.hasFailed).toBe(false);
    });

    it('returns isComplete true and stops polling when status is draft', async () => {
      // Arrange
      mockedGetContent.mockResolvedValue(makeContent('draft'));

      // Act
      const { result } = renderHook(() => useContent('content-123'), {
        wrapper: createWrapper(),
      });

      await waitFor(() => expect(result.current.content).toBeDefined());

      // Assert
      expect(result.current.isComplete).toBe(true);
      expect(result.current.isPolling).toBe(false);
      expect(result.current.hasFailed).toBe(false);
    });

    it('returns hasFailed true and stops polling when status is failed', async () => {
      // Arrange
      mockedGetContent.mockResolvedValue(makeContent('failed'));

      // Act
      const { result } = renderHook(() => useContent('content-123'), {
        wrapper: createWrapper(),
      });

      await waitFor(() => expect(result.current.content).toBeDefined());

      // Assert
      expect(result.current.hasFailed).toBe(true);
      expect(result.current.isPolling).toBe(false);
      expect(result.current.isComplete).toBe(false);
    });
  });

  describe('content data', () => {
    it('exposes title and caption when status is draft', async () => {
      // Arrange
      mockedGetContent.mockResolvedValue(makeContent('draft'));

      // Act
      const { result } = renderHook(() => useContent('content-123'), {
        wrapper: createWrapper(),
      });

      await waitFor(() => expect(result.current.content).toBeDefined());

      // Assert
      expect(result.current.content?.title).toBe('Test Title');
      expect(result.current.content?.caption).toBe('Test caption #test');
    });
  });
});
