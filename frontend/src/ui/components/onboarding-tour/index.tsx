import { useOnboardingTourModel } from './model';
import { OnboardingTourView } from './view';

export function OnboardingTour() {
  const model = useOnboardingTourModel();

  return (
    <OnboardingTourView
      isActive={model.isActive}
      currentStep={model.currentStep}
      currentStepIndex={model.currentStepIndex}
      totalSteps={model.totalSteps}
      isLastStep={model.isLastStep}
      targetRect={model.targetRect}
      tooltipPosition={model.tooltipPosition}
      cardRef={model.cardRef}
      onNext={model.onNext}
      onPrev={model.onPrev}
      onSkip={model.onSkip}
    />
  );
}
