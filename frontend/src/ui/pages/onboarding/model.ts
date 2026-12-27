import { useState } from "react";
import { TOTAL_ONBOARDING_STEPS } from "@entities/onboarding.entity";
import { useOnboardingStatus } from "@services/onboarding/hooks/use-onboarding-status";

const STEP_ESTIMATED_MINUTES: Record<number, number> = {
  1: 3,
  2: 3,
  3: 4,
  4: 3,
  5: 2,
  6: 5,
};

export function useOnboardingModel() {
  const { status, isLoading } = useOnboardingStatus();
  const [currentStep, setCurrentStep] = useState<number>(() => {
    const step = status?.onboarding_step ?? 0;
    return Math.max(1, Math.min(step + 1, TOTAL_ONBOARDING_STEPS));
  });

  function goToStep(step: number) {
    if (step >= 1 && step <= TOTAL_ONBOARDING_STEPS) {
      setCurrentStep(step);
    }
  }

  function goBack() {
    goToStep(currentStep - 1);
  }

  function goNext() {
    goToStep(currentStep + 1);
  }

  function getEstimatedMinutesRemaining(): number {
    let total = 0;
    for (let s = currentStep; s <= TOTAL_ONBOARDING_STEPS; s++) {
      total += STEP_ESTIMATED_MINUTES[s] ?? 3;
    }
    return total;
  }

  return {
    currentStep,
    totalSteps: TOTAL_ONBOARDING_STEPS,
    isLoading,
    workspaceId: status?.workspace_id,
    analysisStatus: status?.analysis_status,
    goToStep,
    goBack,
    goNext,
    estimatedMinutesRemaining: getEstimatedMinutesRemaining(),
    canGoBack: currentStep > 1,
  };
}
