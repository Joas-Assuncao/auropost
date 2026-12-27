import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { I18nextProvider } from 'react-i18next';
import i18n from '@app/i18n';
import { PlanningPageView } from './view';
import type { PlanningPageModel } from './model';
import type { EditorialPlan, EditorialPlanItem } from '@services/planning/types';

vi.mock('@components/layout/sidebar', () => ({
  Sidebar: () => null,
}));

vi.mock('@components/layout/top-bar', () => ({
  TopBar: () => null,
}));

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

function buildPlan(overrides: Partial<EditorialPlan> = {}): EditorialPlan {
  return {
    id: 'plan-1',
    workspace_id: 'ws-1',
    period_start: '2026-06-01',
    period_end: '2026-06-30',
    status: 'ready',
    title: null,
    summary: null,
    planned_count: 1,
    seen_at: null,
    created_at: '2026-06-01T00:00:00Z',
    items: [],
    ...overrides,
  };
}

function buildModel(overrides: Partial<PlanningPageModel> = {}): PlanningPageModel {
  return {
    plan: undefined,
    isLoading: false,
    rejectModal: null,
    openRejectModal: vi.fn(),
    closeRejectModal: vi.fn(),
    toggleRejectPart: vi.fn(),
    setRejectNote: vi.fn(),
    handleApprove: vi.fn(),
    handleRejectConfirm: vi.fn(),
    isApproving: false,
    isRejecting: false,
    canReplan: false,
    replanModalOpen: false,
    replanFeedback: '',
    setReplanFeedback: vi.fn(),
    openReplanModal: vi.fn(),
    closeReplanModal: vi.fn(),
    handleReplanConfirm: vi.fn(),
    isReplanning: false,
    ...overrides,
  };
}

function Wrapper({ children }: { children: React.ReactNode }) {
  return <I18nextProvider i18n={i18n}>{children}</I18nextProvider>;
}

// NOTE: the tests-policy places specs under `frontend/tests/`, mirrored at
// tests/ui/pages/planning/view.spec.tsx (the one vitest actually runs). This
// co-located file predates that policy; kept in sync so `tsc -b` (part of
// `npm run build`) still type-checks it.
describe('PlanningPageView', () => {
  it('shows empty state when no plan', () => {
    render(<PlanningPageView model={buildModel()} />, { wrapper: Wrapper });
    expect(screen.getByText(/nenhum planejamento ainda|no plan yet/i)).toBeTruthy();
  });

  it('shows loading state when isLoading', () => {
    const { container } = render(
      <PlanningPageView model={buildModel({ isLoading: true })} />,
      { wrapper: Wrapper },
    );
    expect(container.querySelector('.animate-spin')).toBeTruthy();
  });

  it('shows generating state when plan is generating', () => {
    const model = buildModel({ plan: buildPlan({ status: 'generating', planned_count: 0 }) });
    render(<PlanningPageView model={model} />, { wrapper: Wrapper });
    expect(screen.getByText(/gerando\.\.\.|generating\.\.\./i)).toBeTruthy();
  });

  it('renders plan items when ready', () => {
    const model = buildModel({
      plan: buildPlan({
        title: 'Junho Editorial',
        summary: 'Resumo do plano.',
        items: [
          buildItem({
            rationale: 'Bom dia para postar.',
            content: {
              id: 'content-1',
              title: 'Post title',
              caption: 'Caption do post #hashtag',
              concept: 'Um conceito criativo aqui.',
              visual_format: 'editorial_photo',
              creative_brief: 'Briefing criativo.',
              status: 'concept',
              image_url: null,
            },
          }),
        ],
      }),
    });

    render(<PlanningPageView model={model} />, { wrapper: Wrapper });

    expect(screen.getByText('Junho Editorial')).toBeTruthy();
    expect(screen.getByText('Um conceito criativo aqui.')).toBeTruthy();
    expect(screen.getByText('Caption do post #hashtag')).toBeTruthy();
  });

  it('shows expired state when plan has expired', () => {
    const model = buildModel({ plan: buildPlan({ status: 'expired', planned_count: 0 }) });
    render(<PlanningPageView model={model} />, { wrapper: Wrapper });
    expect(screen.getByText(/expirou|expired/i)).toBeTruthy();
  });

  it('does not render image container when item has no image yet', () => {
    const model = buildModel({ plan: buildPlan({ items: [buildItem()] }) });
    const { container } = render(<PlanningPageView model={model} />, { wrapper: Wrapper });
    expect(container.querySelector('img')).toBeFalsy();
  });

  it('calls handleApprove when approve button clicked', () => {
    const handleApprove = vi.fn();
    const model = buildModel({ handleApprove, plan: buildPlan({ items: [buildItem()] }) });

    render(<PlanningPageView model={model} />, { wrapper: Wrapper });
    fireEvent.click(screen.getByText(/aprovar|approve/i));

    expect(handleApprove).toHaveBeenCalledWith('item-1');
  });

  it('opens reject modal when reject button clicked', () => {
    const openRejectModal = vi.fn();
    const model = buildModel({ openRejectModal, plan: buildPlan({ items: [buildItem()] }) });

    render(<PlanningPageView model={model} />, { wrapper: Wrapper });
    fireEvent.click(screen.getByText(/recusar|reject/i));

    expect(openRejectModal).toHaveBeenCalledWith('item-1');
  });
});
