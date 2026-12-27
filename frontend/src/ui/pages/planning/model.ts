import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useListPlans } from '@services/planning/hooks/use-list-plans';
import { usePlan } from '@services/planning/hooks/use-plan';
import { useApproveItem } from '@services/planning/hooks/use-approve-item';
import { useRejectItem } from '@services/planning/hooks/use-reject-item';
import { useReplanWithFeedback } from '@services/planning/hooks/use-replan-with-feedback';
import { useToast } from '@/app/contexts/use-toast';
import type { RejectItemRequest } from '@services/planning/types';

const BRIEFING_REVISIONS_TO_UNLOCK_REPLAN = 2;

export interface RejectModalState {
  itemId: string;
  parts: string[];
  note: string;
}

export function usePlanningPageModel(workspaceId: string) {
  const { t } = useTranslation('planning');
  const { showToast } = useToast();

  const { data: listData, isLoading: isListLoading } = useListPlans(workspaceId);
  const latestPlan = listData?.plans?.[0];
  const planId = latestPlan?.id;

  const { data: plan, isLoading: isPlanLoading } = usePlan(planId);

  const approveMutation = useApproveItem(planId ?? '', workspaceId);
  const rejectMutation = useRejectItem(planId ?? '');
  const replanMutation = useReplanWithFeedback(planId ?? '');

  const [rejectModal, setRejectModal] = useState<RejectModalState | null>(null);
  const [replanModalOpen, setReplanModalOpen] = useState(false);
  const [replanFeedback, setReplanFeedback] = useState('');

  const handleApprove = async (itemId: string) => {
    try {
      await approveMutation.mutateAsync(itemId);
      showToast({
        variant: 'success',
        message: t('toast.approved'),
        description: t('toast.approved_description'),
      });
    } catch (err: unknown) {
      const response = (err as { response?: { status?: number; data?: { code?: string; is_trial?: boolean } } })?.response;
      const isTrialQuotaExceeded = response?.status === 402 && response.data?.code === 'QUOTA_EXCEEDED' && response.data?.is_trial === true;
      if (isTrialQuotaExceeded) {
        // Handled globally by TrialLimitModal (see http-client's TRIAL_LIMIT_HIT_EVENT).
      } else if (response?.status === 402) {
        showToast({ variant: 'error', message: t('quota_exceeded.title'), description: t('quota_exceeded.description') });
      } else {
        showToast({ variant: 'error', message: t('toast.error') });
      }
    }
  };

  const openRejectModal = (itemId: string) => {
    setRejectModal({ itemId, parts: [], note: '' });
  };

  const closeRejectModal = () => setRejectModal(null);

  const toggleRejectPart = (part: string) => {
    if (!rejectModal) return;
    const parts = rejectModal.parts.includes(part)
      ? rejectModal.parts.filter((p) => p !== part)
      : [...rejectModal.parts, part];
    setRejectModal({ ...rejectModal, parts });
  };

  const setRejectNote = (note: string) => {
    if (!rejectModal) return;
    setRejectModal({ ...rejectModal, note });
  };

  const handleRejectConfirm = async () => {
    if (!rejectModal || rejectModal.parts.length === 0) return;
    const body: RejectItemRequest = {
      rejected_parts: rejectModal.parts,
      revision_note: rejectModal.note || undefined,
    };
    try {
      await rejectMutation.mutateAsync({ itemId: rejectModal.itemId, body });
      showToast({ variant: 'success', message: t('toast.rejected') });
      closeRejectModal();
    } catch {
      showToast({ variant: 'error', message: t('toast.error') });
    }
  };

  const canReplan = !!plan?.items?.some(
    (item) =>
      item.approval_status === 'pending' &&
      item.briefing_revision_count >= BRIEFING_REVISIONS_TO_UNLOCK_REPLAN,
  );

  const openReplanModal = () => {
    setReplanFeedback('');
    setReplanModalOpen(true);
  };

  const closeReplanModal = () => setReplanModalOpen(false);

  const handleReplanConfirm = async () => {
    if (!replanFeedback.trim()) return;
    try {
      await replanMutation.mutateAsync({ feedback: replanFeedback.trim() });
      showToast({ variant: 'success', message: t('toast.replanned') });
      closeReplanModal();
    } catch {
      showToast({ variant: 'error', message: t('toast.error') });
    }
  };

  const isLoading = isListLoading || isPlanLoading;

  return {
    plan,
    isLoading,
    rejectModal,
    openRejectModal,
    closeRejectModal,
    toggleRejectPart,
    setRejectNote,
    handleApprove,
    handleRejectConfirm,
    isApproving: approveMutation.isPending,
    isRejecting: rejectMutation.isPending,
    canReplan,
    replanModalOpen,
    replanFeedback,
    setReplanFeedback,
    openReplanModal,
    closeReplanModal,
    handleReplanConfirm,
    isReplanning: replanMutation.isPending,
  };
}

export type PlanningPageModel = ReturnType<typeof usePlanningPageModel>;
