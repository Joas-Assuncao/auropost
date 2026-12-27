import { httpClient } from '@services/http-client';
import type {
  CheckoutSessionRequest,
  CheckoutSessionResponse,
  EndTrialResponse,
  Plan,
  PortalSessionResponse,
  Quota,
  Subscription,
  SubscriptionChangeRequest,
  SubscriptionChangeResponse,
} from './types';

export interface SubscriptionData {
  subscription: Subscription | null;
  quota: Quota | null;
}

export const billingService = {
  getPlans,
  getSubscriptionData,
  createCheckoutSession,
  createPortalSession,
  changePlan,
  endTrial,
};

async function getPlans(): Promise<Plan[]> {
  const { data } = await httpClient.get<{ plans: Plan[] }>('/billing/plans');
  return data.plans;
}

async function getSubscriptionData(): Promise<SubscriptionData> {
  const { data } = await httpClient.get<SubscriptionData>('/billing/subscription');
  return data;
}

async function createCheckoutSession(input: CheckoutSessionRequest): Promise<CheckoutSessionResponse> {
  const { data } = await httpClient.post<CheckoutSessionResponse>('/billing/checkout-session', input);
  return data;
}

async function createPortalSession(returnUrl: string): Promise<PortalSessionResponse> {
  const { data } = await httpClient.post<PortalSessionResponse>('/billing/portal-session', { return_url: returnUrl });
  return data;
}

async function changePlan(input: SubscriptionChangeRequest): Promise<SubscriptionChangeResponse> {
  const { data } = await httpClient.post<SubscriptionChangeResponse>('/billing/subscription/change', input);
  return data;
}

async function endTrial(): Promise<EndTrialResponse> {
  const { data } = await httpClient.post<EndTrialResponse>('/billing/subscription/end-trial');
  return data;
}
