export interface IOnboardingStatus {
  workspace_id: string;
  workspace_name: string;
  onboarding_step: number;
  analysis_status: "pending" | "running" | "done" | "failed";
  onboarding_completed: boolean;
  logo_url: string | null;
  site_url: string | null;
  instagram_url: string | null;
  industry: string | null;
  timezone: string | null;
}

export interface IWorkspaceBrand {
  name: string;
  industry: string;
  logo_url: string | null;
  site_url: string | null;
  instagram_url: string | null;
  timezone: string;
}

export interface IOnboardingStep {
  step: number;
  label: string;
  estimatedMinutes: number;
}

export const ONBOARDING_STEPS: IOnboardingStep[] = [
  { step: 1, label: "onboarding.steps.step1", estimatedMinutes: 3 },
  { step: 2, label: "onboarding.steps.step2", estimatedMinutes: 3 },
  { step: 3, label: "onboarding.steps.step3", estimatedMinutes: 4 },
  { step: 4, label: "onboarding.steps.step4", estimatedMinutes: 3 },
  { step: 5, label: "onboarding.steps.step5", estimatedMinutes: 2 },
  { step: 6, label: "onboarding.steps.step6", estimatedMinutes: 5 },
];

export const TOTAL_ONBOARDING_STEPS = ONBOARDING_STEPS.length;
