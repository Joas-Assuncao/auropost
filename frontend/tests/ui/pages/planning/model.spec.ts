import { renderHook, waitFor, act } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import type { ReactNode } from 'react';
import React from 'react';
import { usePlanningPageModel } from '@pages/planning/model';
import type { EditorialPlan, EditorialPlanItem } from '@services/planning/types';

vi.mock('@services/planning', () => ({
  planningService: {
    listByWorkspace: vi.fn(),
    getPlan: vi.fn(),
    approveItem: vi.fn(),
    rejectItem: vi.fn(),
    replanWithFeedback: vi.fn(),
  },
}));

vi.mock('@/app/contexts/use-toast', () => ({
  useToast: () => ({ showToast: vi.fn() }),
}));

const { planningService } = await import('@services/planning');
const mockedGetPlan = vi.mocked(planningService.getPlan);
const mockedListByWorkspace = vi.mocked(planningService.listByWorkspace);
const mockedReplanWithFeedback = vi.mocked(planningService.replanWithFeedback);

function buildItem(overrides: Partial<EditorialPlanItem> = {}): EditorialPlanItem {
  return {
    id: 'item-1',
    planned_date: '2026-06-10',
    position: 0,
    rationale: null,
    approval_status: 'pending',
    rejected_parts: null,
    revision_note: null,
    revision_count: 0,
    briefing_revision_count: 0,
    commemorative_date: null,
    content: {
      id: 'content-1',
      title: 'T',
      caption: 'C',
      concept: 'concept',
      visual_format: 'editorial_photo',
      creative_brief: 'brief',
      status: 'concept',
      image_url: null,
    },
    ...overrides,
  };
}

function buildPlan(items: EditorialPlanItem[]): EditorialPlan {
  return {
    id: 'plan-1',
    workspace_id: 'ws-1',
    period_start: '2026-06-01',
    period_end: '2026-06-30',
    status: 'ready',
    title: 'Junho',
    summary: null,
    planned_count: items.length,
    seen_at: null,
    created_at: '2026-06-01T00:00:00Z',
    items,
  };
}

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return React.createElement(QueryClientProvider, { client: queryClient }, children);
  };
}

async function setupWithPlan(items: EditorialPlanItem[]) {
  mockedListByWorkspace.mockResolvedValue({ plans: [{ ...buildPlan(items), items: undefined }] });
  mockedGetPlan.mockResolvedValue(buildPlan(items));

  const { result } = renderHook(() => usePlanningPageModel('ws-1'), { wrapper: createWrapper() });

  await waitFor(() => expect(result.current.plan).toBeDefined());
  return result;
}

describe('Hook: usePlanningPageModel', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('canReplan', () => {
    it('is false when no item has reached the briefing revision threshold', async () => {
      const result = await setupWithPlan([buildItem({ briefing_revision_count: 1 })]);
      expect(result.current.canReplan).toBe(false);
    });

    it('is true when a pending item reached 2 briefing revisions', async () => {
      const result = await setupWithPlan([buildItem({ briefing_revision_count: 2 })]);
      expect(result.current.canReplan).toBe(true);
    });

    it('is false when only an approved item reached the threshold', async () => {
      const result = await setupWithPlan([
        buildItem({ approval_status: 'approved', briefing_revision_count: 3 }),
      ]);
      expect(result.current.canReplan).toBe(false);
    });
  });

  describe('replan modal', () => {
    it('opens with empty feedback and closes without submitting', async () => {
      const result = await setupWithPlan([buildItem({ briefing_revision_count: 2 })]);

      act(() => result.current.openReplanModal());
      expect(result.current.replanModalOpen).toBe(true);
      expect(result.current.replanFeedback).toBe('');

      act(() => result.current.closeReplanModal());
      expect(result.current.replanModalOpen).toBe(false);
      expect(mockedReplanWithFeedback).not.toHaveBeenCalled();
    });

    it('does not submit when feedback is blank', async () => {
      const result = await setupWithPlan([buildItem({ briefing_revision_count: 2 })]);

      act(() => result.current.openReplanModal());
      act(() => result.current.setReplanFeedback('   '));
      await act(async () => {
        await result.current.handleReplanConfirm();
      });

      expect(mockedReplanWithFeedback).not.toHaveBeenCalled();
    });

    it('submits trimmed feedback and closes the modal on success', async () => {
      mockedReplanWithFeedback.mockResolvedValue({ ok: true, replanned_count: 1 });
      const result = await setupWithPlan([buildItem({ briefing_revision_count: 2 })]);

      act(() => result.current.openReplanModal());
      act(() => result.current.setReplanFeedback('  quero um tom mais divertido  '));
      await act(async () => {
        await result.current.handleReplanConfirm();
      });

      expect(mockedReplanWithFeedback).toHaveBeenCalledWith('plan-1', {
        feedback: 'quero um tom mais divertido',
      });
      await waitFor(() => expect(result.current.replanModalOpen).toBe(false));
    });

    it('keeps the modal open when the request fails', async () => {
      mockedReplanWithFeedback.mockRejectedValue(new Error('network error'));
      const result = await setupWithPlan([buildItem({ briefing_revision_count: 2 })]);

      act(() => result.current.openReplanModal());
      act(() => result.current.setReplanFeedback('feedback'));
      await act(async () => {
        await result.current.handleReplanConfirm();
      });

      expect(result.current.replanModalOpen).toBe(true);
    });
  });
});
