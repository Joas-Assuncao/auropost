export interface PlanLimits {
  posts_per_month: number;
  emails_per_month: number;
  blog_articles_per_month: number;
  max_workspaces: number;
  max_team_members: number;
  competitors: number;
}

export interface Plan {
  id: string;
  name: string;
  price_monthly: number;
  price_yearly: number;
  lookup_key_monthly: string | null;
  lookup_key_yearly: string | null;
  limits: PlanLimits;
}

export interface Subscription {
  id: string;
  plan_id: string;
  plan_name: string;
  lookup_key: string | null;
  status: 'trialing' | 'active' | 'past_due' | 'canceled' | 'incomplete';
  current_period_end: string;
  trial_end: string | null;
  cancel_at_period_end: boolean;
  cancel_at: string | null;
}

export interface Quota {
  used: number;
  quota: number;
  remaining: number;
  period_start: string;
  period_end: string;
  is_trial: boolean;
  is_blocked: boolean;
}

export interface CheckoutSessionRequest {
  plan_lookup_key: string;
  success_url: string;
  cancel_url: string;
}

export interface CheckoutSessionResponse {
  checkout_url: string;
  session_id: string;
}

export interface PortalSessionResponse {
  portal_url: string;
}

export interface SubscriptionChangeRequest {
  plan_lookup_key: string;
}

export interface SubscriptionChangeResponse {
  subscription_id: string;
  new_plan: string;
}

export interface EndTrialResponse {
  subscription_id: string;
  status: string;
}
