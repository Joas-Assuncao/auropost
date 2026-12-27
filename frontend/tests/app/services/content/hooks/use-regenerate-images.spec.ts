import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { ReactNode } from 'react';
import React from 'react';
import { useRegenerateImages } from '@services/content/hooks/use-regenerate-images';
import { contentService } from '@services/content';

vi.mock('@services/content', () => ({
  contentService: {
    regenerateImages: vi.fn(),
  },
}));

const mockedRegenerate = vi.mocked(contentService.regenerateImages);

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return React.createElement(QueryClientProvider, { client: queryClient }, children);
  };
}

describe('Hook: useRegenerateImages', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('calls the service with the content id and instructions', async () => {
    mockedRegenerate.mockResolvedValue({ content_id: 'content-123', status: 'generating' });

    const { result } = renderHook(() => useRegenerateImages('content-123'), {
      wrapper: createWrapper(),
    });

    await result.current.regenerateImages({ instructions: 'texto amarelo' });

    expect(mockedRegenerate).toHaveBeenCalledWith('content-123', {
      instructions: 'texto amarelo',
    });
  });

  it('exposes isRegenerating false before mutating', () => {
    const { result } = renderHook(() => useRegenerateImages('content-123'), {
      wrapper: createWrapper(),
    });

    expect(result.current.isRegenerating).toBe(false);
  });

  it('supports regenerating without instructions', async () => {
    mockedRegenerate.mockResolvedValue({ content_id: 'content-123', status: 'generating' });

    const { result } = renderHook(() => useRegenerateImages('content-123'), {
      wrapper: createWrapper(),
    });

    await result.current.regenerateImages({});
    await waitFor(() => expect(mockedRegenerate).toHaveBeenCalledWith('content-123', {}));
  });
});
