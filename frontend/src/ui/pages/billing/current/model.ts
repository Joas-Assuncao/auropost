import { useEffect } from 'react';
import { useNavigate } from '@tanstack/react-router';
import { useSubscription } from '@services/billing/hooks/use-subscription';
import { useCreatePortalSession } from '@services/billing/hooks/use-create-portal-session';
import { usePlans } from '@services/billing/hooks/use-plans';
import { useToast } from '@app/contexts/use-toast';
import { useTranslation } from 'react-i18next';
import type { Plan } from '@services/billing/types';

export function useBillingCurrentModel() {
  const { t } = useTranslation('billing');
  const navigate = useNavigate();
  const { showToast } = useToast();
  const { subscription, isLoading: subscriptionLoading } = useSubscription();
  const { plans } = usePlans();
  const { createPortalSession, isPending: portalPending } = useCreatePortalSession();

  useEffect(() => {
    if (!subscriptionLoading && subscription === null) {
      navigate({ to: '/billing/plans', replace: true });
    }
  }, [subscription, subscriptionLoading, navigate]);

  const currentPlan: Plan | undefined = plans.find(
    (p) => p.id === subscription?.plan_id
  );

  const trialDaysLeft = subscription?.trial_end
    ? Math.max(0, Math.ceil((new Date(subscription.trial_end).getTime() - Date.now()) / (1000 * 60 * 60 * 24)))
    : null;

  const onManageSubscription = async () => {
    try {
      const result = await createPortalSession(`${window.location.origin}/billing`);
      window.location.href = result.portal_url;
    } catch {
      showToast({ variant: 'error', message: t('toast.canceled') });
    }
  };

  const onChangePlan = () => {
    navigate({ to: '/billing/plans' });
  };

  return {
    subscription,
    isLoading: subscriptionLoading,
    currentPlan,
    trialDaysLeft,
    onManageSubscription,
    onChangePlan,
    portalPending,
  };
}

export type BillingCurrentModel = ReturnType<typeof useBillingCurrentModel>;
