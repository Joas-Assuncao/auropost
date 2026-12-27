import { lazy, Suspense } from "react";
import { useOnboardingModel } from "./model";
import { OnboardingView } from "./view";

const Step1Brand = lazy(() =>
  import("./components/step-1-brand").then((m) => ({ default: m.Step1Brand })),
);
const Step2Visual = lazy(() =>
  import("./components/step-2-visual").then((m) => ({ default: m.Step2Visual })),
);
const Step3Dna = lazy(() =>
  import("./components/step-2-dna").then((m) => ({ default: m.Step2Dna })),
);
const Step4Personas = lazy(() =>
  import("./components/step-3-personas").then((m) => ({ default: m.Step3Personas })),
);
const Step5Channels = lazy(() =>
  import("./components/step-4-channels").then((m) => ({ default: m.Step4Channels })),
);
const Step6Demo = lazy(() =>
  import("./components/step-5-demo").then((m) => ({ default: m.Step5Demo })),
);

const STEP_COMPONENTS: Record<number, React.ComponentType<{ onNext: () => void }>> = {
  1: Step1Brand,
  2: Step2Visual,
  3: Step3Dna,
  4: Step4Personas,
  5: Step5Channels,
  6: Step6Demo,
};

export function OnboardingPage() {
  const model = useOnboardingModel();
  const StepComponent = STEP_COMPONENTS[model.currentStep] ?? Step1Brand;

  const stepContent = (
    <Suspense fallback={<div className="animate-pulse h-64 bg-muted rounded-lg" />}>
      <StepComponent onNext={model.goNext} />
    </Suspense>
  );

  return <OnboardingView {...model} stepContent={stepContent} />;
}
