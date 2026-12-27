import { useTranslation } from "react-i18next";

interface ProgressIndicatorProps {
  currentStep: number;
  totalSteps: number;
  estimatedMinutesRemaining: number;
}

export function ProgressIndicator({
  currentStep,
  totalSteps,
  estimatedMinutesRemaining,
}: ProgressIndicatorProps) {
  const { t } = useTranslation("onboarding");
  const percentage = Math.round((currentStep / totalSteps) * 100);

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between text-sm text-muted-foreground">
        <span>
          {t("progress.stepOf", { current: currentStep, total: totalSteps })}
        </span>
        <span>
          {t("progress.estimatedMinutes", { minutes: estimatedMinutesRemaining })}
        </span>
      </div>
      <div className="h-2 bg-muted rounded-full overflow-hidden">
        <div
          className="h-full bg-primary rounded-full transition-all duration-300"
          style={{ width: `${percentage}%` }}
          role="progressbar"
          aria-valuenow={currentStep}
          aria-valuemin={1}
          aria-valuemax={totalSteps}
        />
      </div>
    </div>
  );
}
