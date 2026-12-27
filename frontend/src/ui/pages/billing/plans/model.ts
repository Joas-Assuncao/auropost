import { useEffect, useState } from 'react';
import { useNavigate } from '@tanstack/react-router';
import { useTranslation } from 'react-i18next';
import { usePlans } from '@services/billing/hooks/use-plans';
import { useSubscription } from '@services/billing/hooks/use-subscription';
import { useCreateCheckout } from '@services/billing/hooks/use-create-checkout';
import { useChangePlan } from '@services/billing/hooks/use-change-plan';
import { useToast } from '@app/contexts/use-toast';
import type { Plan } from '@services/billing/types';

export function useBillingPlansModel() {
  const { t } = useTranslation('billing');
  const navigate = useNavigate();
  const { showToast } = useToast();
  const [period, setPeriod] = useState<'monthly' | 'yearly'>('monthly');
  const [loadingPlanId, setLoadingPlanId] = useState<string | null>(null);

  const { plans, isLoading: plansLoading } = usePlans();
  const { subscription, isLoading: subscriptionLoading } = useSubscription();
  const { createCheckout } = useCreateCheckout();
  const { changePlan } = useChangePlan();

  const isLoading = plansLoading || subscriptionLoading;

  const currentLookupKey = subscription?.lookup_key ?? null;

  const isCurrentPlan = (plan: Plan) => {
    const key = period === 'monthly' ? plan.lookup_key_monthly : plan.lookup_key_yearly;
    return key === currentLookupKey;
  };

  useEffect(() => {
    if (!currentLookupKey || plans.length === 0) return;
    const matchYearly = plans.some((p) => p.lookup_key_yearly === currentLookupKey);
    setPeriod(matchYearly ? 'yearly' : 'monthly');
  }, [currentLookupKey, plans]);

  const getPlanLookupKey = (plan: Plan) =>
    period === 'monthly' ? plan.lookup_key_monthly : plan.lookup_key_yearly;

  const getPlanPrice = (plan: Plan) =>
    period === 'monthly' ? plan.price_monthly : plan.price_yearly;

  const onSelectPlan = async (plan: Plan) => {
    const lookupKey = getPlanLookupKey(plan);
    if (!lookupKey) return;

    setLoadingPlanId(plan.id);
    try {
      if (!subscription) {
        const result = await createCheckout({
          plan_lookup_key: lookupKey,
          success_url: `${window.location.origin}/dashboard?billing=success`,
          cancel_url: `${window.location.origin}/dashboard?billing=canceled`,
        });
        window.location.href = result.checkout_url;
      } else {
        await changePlan({ plan_lookup_key: lookupKey });
        showToast({ variant: 'success', message: t('toast.planChanged') });
        navigate({ to: '/billing' });
      }
    } catch {
      showToast({ variant: 'error', message: t('toast.canceled') });
    } finally {
      setLoadingPlanId(null);
    }
  };

  return {
    period,
    setPeriod,
    plans,
    isLoading,
    subscription,
    isCurrentPlan,
    getPlanLookupKey,
    getPlanPrice,
    onSelectPlan,
    loadingPlanId,
  };
}

export type BillingPlansModel = ReturnType<typeof useBillingPlansModel>;
