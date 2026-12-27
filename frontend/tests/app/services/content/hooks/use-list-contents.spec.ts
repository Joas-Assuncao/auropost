import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { ReactNode } from 'react';
import React from 'react';
import { useListContents } from '@services/content/hooks/use-list-contents';
import { contentService } from '@services/content';
import type { ContentListItem } from '@services/content/types';

vi.mock('@services/content', () => ({
  contentService: {
    startGeneration: vi.fn(),
    getContent: vi.fn(),
    listByWorkspace: vi.fn(),
    publish: vi.fn(),
    updateImages: vi.fn(),
  },
}));

const mockedList = vi.mocked(contentService.listByWorkspace);

const MOCK_ITEMS: ContentListItem[] = [
  {
    id: 'c-1',
    title: 'Summer Campaign',
    caption_preview: 'Discover our new collection...',
    status: 'draft',
    thumbnail_url: 'https://example.com/img.jpg',
    created_at: '2026-04-28T10:00:00+00:00',
  },
];

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return React.createElement(QueryClientProvider, { client: queryClient }, children);
  };
}

describe('Hook: useListContents', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('returns contents after successful fetch', async () => {
    // Arrange
    mockedList.mockResolvedValue({ items: MOCK_ITEMS, next_cursor: null, has_more: false });
    const { result } = renderHook(() => useListContents('ws-1'), { wrapper: createWrapper() });

    // Assert
    await waitFor(() => expect(result.current.isLoading).toBe(false));
    expect(result.current.contents).toHaveLength(1);
    expect(result.current.contents[0].id).toBe('c-1');
  });

  it('returns empty array when workspace has no contents', async () => {
    // Arrange
    mockedList.mockResolvedValue({ items: [], next_cursor: null, has_more: false });
    const { result } = renderHook(() => useListContents('ws-1'), { wrapper: createWrapper() });

    // Assert
    await waitFor(() => expect(result.current.isLoading).toBe(false));
    expect(result.current.contents).toHaveLength(0);
  });

  it('does not fetch when workspaceId is undefined', () => {
    // Arrange
    const { result } = renderHook(() => useListContents(undefined), { wrapper: createWrapper() });

    // Assert
    expect(result.current.isLoading).toBe(false);
    expect(mockedList).not.toHaveBeenCalled();
  });

  it('exposes error when fetch fails', async () => {
    // Arrange
    mockedList.mockRejectedValue(new Error('Network error'));
    const { result } = renderHook(() => useListContents('ws-1'), { wrapper: createWrapper() });

    // Assert
    await waitFor(() => expect(result.current.error).toBeTruthy());
  });
});
