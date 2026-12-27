import { createPortal } from 'react-dom';
import { useTranslation } from 'react-i18next';
import { Button } from '@components/button';
import { cn } from '@lib/cn';
import type { Rect, TooltipPosition } from '@services/tour/position';
import type { TourStep } from '@services/tour/types';

const SPOTLIGHT_PADDING = 8;

interface OnboardingTourViewProps {
  isActive: boolean;
  currentStep?: TourStep;
  currentStepIndex: number;
  totalSteps: number;
  isLastStep: boolean;
  targetRect: Rect | null;
  tooltipPosition: TooltipPosition | null;
  cardRef: React.RefObject<HTMLDivElement | null>;
  onNext: () => void;
  onPrev: () => void;
  onSkip: () => void;
}

export function OnboardingTourView({
  isActive,
  currentStep,
  currentStepIndex,
  totalSteps,
  isLastStep,
  targetRect,
  tooltipPosition,
  cardRef,
  onNext,
  onPrev,
  onSkip,
}: OnboardingTourViewProps) {
  const { t } = useTranslation('tour');

  if (!isActive || !currentStep) return null;

  return createPortal(
    <div className="fixed inset-0 z-[100]">
      {targetRect ? (
        <div
          className="absolute rounded-lg transition-all duration-300 pointer-events-none"
          style={{
            top: targetRect.top - SPOTLIGHT_PADDING,
            left: targetRect.left - SPOTLIGHT_PADDING,
            width: targetRect.width + SPOTLIGHT_PADDING * 2,
            height: targetRect.height + SPOTLIGHT_PADDING * 2,
            boxShadow: '0 0 0 9999px rgba(0,0,0,0.65)',
          }}
          aria-hidden="true"
        />
      ) : null}

      <div
        ref={cardRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby="tour-step-title"
        aria-describedby="tour-step-description"
        tabIndex={-1}
        className={cn(
          'absolute w-[min(20rem,calc(100vw-2rem))] rounded-xl border border-outline-variant/40 bg-surface-container-high p-5 shadow-2xl transition-all duration-300 focus:outline-none',
        )}
        style={
          tooltipPosition
            ? { top: tooltipPosition.top, left: tooltipPosition.left }
            : { top: '50%', left: '50%', transform: 'translate(-50%, -50%)' }
        }
      >
        <p className="text-[0.6875rem] uppercase font-bold tracking-wider text-on-surface-variant mb-2">
          {t('stepCounter', { current: currentStepIndex + 1, total: totalSteps })}
        </p>
        <h3 id="tour-step-title" className="text-base font-bold text-on-surface mb-1">
          {t(currentStep.titleKey as never)}
        </h3>
        <p id="tour-step-description" aria-live="polite" className="text-sm text-on-surface-variant mb-4">
          {t(currentStep.descriptionKey as never)}
        </p>

        <div className="flex items-center justify-between gap-2">
          <button
            type="button"
            onClick={onSkip}
            className="text-xs font-medium text-on-surface-variant hover:text-on-surface transition-colors"
          >
            {t('skip')}
          </button>

          <div className="flex items-center gap-2">
            {currentStepIndex > 0 && (
              <Button variant="outline" size="sm" onClick={onPrev}>
                {t('prev')}
              </Button>
            )}
            <Button variant="primary" size="sm" onClick={onNext}>
              {isLastStep ? t('done') : t('next')}
            </Button>
          </div>
        </div>
      </div>
    </div>,
    document.body,
  );
}
