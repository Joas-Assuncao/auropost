import { useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { TRIAL_LIMIT_HIT_EVENT } from '@services/http-client';
import { useEndTrial } from '@services/billing/hooks/use-end-trial';
import { useCreatePortalSession } from '@services/billing/hooks/use-create-portal-session';
import { useToast } from '@/app/contexts/use-toast';

export function useTrialLimitModalModel() {
  const { t } = useTranslation(['billing', 'apiErrors']);
  const { showToast } = useToast();
  const [isOpen, setIsOpen] = useState(false);
  const [paymentFailed, setPaymentFailed] = useState(false);

  const { endTrial, isPending } = useEndTrial();
  const { createPortalSession, isPending: isCreatingPortal } = useCreatePortalSession();

  useEffect(() => {
    const handleTrialLimitHit = () => {
      setPaymentFailed(false);
      setIsOpen(true);
    };
    window.addEventListener(TRIAL_LIMIT_HIT_EVENT, handleTrialLimitHit);
    return () => window.removeEventListener(TRIAL_LIMIT_HIT_EVENT, handleTrialLimitHit);
  }, []);

  const close = () => {
    setIsOpen(false);
    setPaymentFailed(false);
  };

  const confirmEndTrial = async () => {
    try {
      await endTrial();
      showToast({ variant: 'success', message: t('billing:trialLimitModal.successToast') });
      close();
    } catch (err: unknown) {
      const code = (err as { response?: { data?: { code?: string } } })?.response?.data?.code;
      if (code === 'PAYMENT_FAILED') {
        setPaymentFailed(true);
      } else {
        showToast({
          variant: 'error',
          message: t(`apiErrors:${code ?? 'fallback'}`, { defaultValue: t('apiErrors:fallback') }),
        });
      }
    }
  };

  const openBillingPortal = async () => {
    try {
      const { portal_url } = await createPortalSession(window.location.href);
      window.location.href = portal_url;
    } catch {
      showToast({ variant: 'error', message: t('apiErrors:fallback') });
    }
  };

  return {
    isOpen,
    isPending,
    isCreatingPortal,
    paymentFailed,
    close,
    confirmEndTrial,
    openBillingPortal,
  };
}

export type TrialLimitModalModel = ReturnType<typeof useTrialLimitModalModel>;
