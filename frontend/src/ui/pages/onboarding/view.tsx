import { useTranslation } from "react-i18next";
import { OnboardingErrorBoundary } from "./components/onboarding-error-boundary";
import { ProgressIndicator } from "./components/progress-indicator";
import type { useOnboardingModel } from "./model";
import { cn } from "@lib/cn";
import { buttonVariants } from "@/component-registry";

type OnboardingViewProps = ReturnType<typeof useOnboardingModel> & {
  stepContent: React.ReactNode;
};

export function OnboardingView({
  currentStep,
  totalSteps,
  estimatedMinutesRemaining,
  canGoBack,
  goBack,
  stepContent,
}: OnboardingViewProps) {
  const { t } = useTranslation("onboarding");

  return (
    <div className="min-h-screen bg-background flex flex-col">
      {/* Header */}
      <header className="shrink-0 border-b border-outline-variant/10 bg-background/80 backdrop-blur-md px-6 py-4 flex items-center">
        <img src="/Logotype.svg" alt="Auropost" className="h-7 w-auto" />
      </header>

      <main className="flex-1 flex flex-col items-center px-4 py-10">
        <div className="w-full max-w-xl space-y-8">
          <ProgressIndicator
            currentStep={currentStep}
            totalSteps={totalSteps}
            estimatedMinutesRemaining={estimatedMinutesRemaining}
          />

          {/* Step card */}
          <div className="rounded-xl bg-surface-container backdrop-blur-xl border border-outline-variant/10 p-6 space-y-6">
            <OnboardingErrorBoundary>
              {stepContent}
            </OnboardingErrorBoundary>
          </div>

          {canGoBack && (
            <button
              type="button"
              onClick={goBack}
              className={cn(buttonVariants({ variant: "ghost", size: "sm" }))}
            >
              {t("navigation.back")}
            </button>
          )}
        </div>
      </main>
    </div>
  );
}
