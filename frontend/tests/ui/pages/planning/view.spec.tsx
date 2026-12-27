import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { I18nextProvider } from 'react-i18next';
import i18n from '@app/i18n';
import { PlanningPageView } from '@pages/planning/view';
import type { PlanningPageModel } from '@pages/planning/model';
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

describe('Component: PlanningPageView', () => {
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

  describe('replan with feedback', () => {
    it('does not show the replan banner when canReplan is false', () => {
      const model = buildModel({ canReplan: false, plan: buildPlan({ items: [buildItem()] }) });
      render(<PlanningPageView model={model} />, { wrapper: Wrapper });
      expect(screen.queryByText(/refazer planejamento|redo plan/i)).not.toBeInTheDocument();
    });

    it('shows the replan banner when canReplan is true', () => {
      const model = buildModel({ canReplan: true, plan: buildPlan({ items: [buildItem()] }) });
      render(<PlanningPageView model={model} />, { wrapper: Wrapper });
      expect(screen.getByText(/refazer planejamento|redo plan/i)).toBeInTheDocument();
    });

    it('opens the replan modal when the banner action is clicked', () => {
      const openReplanModal = vi.fn();
      const model = buildModel({ canReplan: true, openReplanModal, plan: buildPlan({ items: [buildItem()] }) });

      render(<PlanningPageView model={model} />, { wrapper: Wrapper });
      fireEvent.click(screen.getByText(/refazer planejamento|redo plan/i));

      expect(openReplanModal).toHaveBeenCalledTimes(1);
    });

    it('does not render the replan modal when replanModalOpen is false', () => {
      const model = buildModel({ canReplan: true, replanModalOpen: false, plan: buildPlan({ items: [buildItem()] }) });
      render(<PlanningPageView model={model} />, { wrapper: Wrapper });
      expect(screen.queryByPlaceholderText(/tom mais divertido|playful, less formal/i)).not.toBeInTheDocument();
    });

    it('renders the replan modal and disables confirm when feedback is empty', () => {
      const model = buildModel({
        canReplan: true,
        replanModalOpen: true,
        replanFeedback: '',
        plan: buildPlan({ items: [buildItem()] }),
      });
      render(<PlanningPageView model={model} />, { wrapper: Wrapper });

      expect(screen.getByPlaceholderText(/tom mais divertido|playful, less formal/i)).toBeInTheDocument();
      expect(screen.getByText(/refazer com este feedback|redo with this feedback/i)).toBeDisabled();
    });

    it('calls handleReplanConfirm when confirm is clicked with feedback filled', () => {
      const handleReplanConfirm = vi.fn();
      const model = buildModel({
        canReplan: true,
        replanModalOpen: true,
        replanFeedback: 'Quero um tom mais divertido',
        handleReplanConfirm,
        plan: buildPlan({ items: [buildItem()] }),
      });
      render(<PlanningPageView model={model} />, { wrapper: Wrapper });

      fireEvent.click(screen.getByText(/refazer com este feedback|redo with this feedback/i));

      expect(handleReplanConfirm).toHaveBeenCalledTimes(1);
    });

    it('closes the replan modal when cancel is clicked', () => {
      const closeReplanModal = vi.fn();
      const model = buildModel({
        canReplan: true,
        replanModalOpen: true,
        closeReplanModal,
        plan: buildPlan({ items: [buildItem()] }),
      });
      render(<PlanningPageView model={model} />, { wrapper: Wrapper });

      fireEvent.click(screen.getByText(/^cancelar$|^cancel$/i));

      expect(closeReplanModal).toHaveBeenCalledTimes(1);
    });
  });
});
