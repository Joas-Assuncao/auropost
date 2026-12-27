import { useEffect, useRef, useState } from 'react';
import { useTourContext } from '@services/tour/tour-context';
import { computeTooltipPosition, type Rect, type TooltipPosition } from '@services/tour/position';

const DEFAULT_TOOLTIP_SIZE = { width: 320, height: 180 };
const MOBILE_BREAKPOINT = 1024;

function getTargetRect(targetId: string): Rect | null {
  const element = document.querySelector(`[data-tour-id="${targetId}"]`);
  if (!element) return null;
  const rect = element.getBoundingClientRect();
  return { top: rect.top, left: rect.left, width: rect.width, height: rect.height };
}

export function useOnboardingTourModel() {
  const tour = useTourContext();
  const cardRef = useRef<HTMLDivElement>(null);
  const [targetRect, setTargetRect] = useState<Rect | null>(null);
  const [tooltipPosition, setTooltipPosition] = useState<TooltipPosition | null>(null);

  const { isActive, currentStep, currentStepIndex, steps } = tour;
  const isMobile = typeof window !== 'undefined' && window.innerWidth < MOBILE_BREAKPOINT;
  const isLastStep = currentStepIndex === steps.length - 1;

  useEffect(() => {
    if (!isActive || !currentStep) return;
    const step = currentStep;

    function recompute() {
      const rect = getTargetRect(step.targetId);
      setTargetRect(rect);
      if (rect) {
        const tooltipSize = cardRef.current
          ? { width: cardRef.current.offsetWidth, height: cardRef.current.offsetHeight }
          : DEFAULT_TOOLTIP_SIZE;
        setTooltipPosition(
          computeTooltipPosition(rect, step.placement, tooltipSize, {
            width: window.innerWidth,
            height: window.innerHeight,
          }),
        );
      }
    }

    const element = document.querySelector(`[data-tour-id="${step.targetId}"]`);
    element?.scrollIntoView?.({ block: 'center', behavior: 'smooth' });

    const frame = requestAnimationFrame(recompute);
    const raf2 = requestAnimationFrame(() => requestAnimationFrame(recompute));

    window.addEventListener('resize', recompute);
    window.addEventListener('scroll', recompute, true);

    return () => {
      cancelAnimationFrame(frame);
      cancelAnimationFrame(raf2);
      window.removeEventListener('resize', recompute);
      window.removeEventListener('scroll', recompute, true);
    };
  }, [isActive, currentStep]);

  useEffect(() => {
    if (isActive) {
      cardRef.current?.focus();
    }
  }, [isActive, currentStepIndex]);

  useEffect(() => {
    if (!isActive) return;

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') {
        event.preventDefault();
        tour.skip();
        return;
      }
      if (event.key === 'ArrowRight' || event.key === 'Enter') {
        event.preventDefault();
        tour.next();
        return;
      }
      if (event.key === 'ArrowLeft') {
        event.preventDefault();
        tour.prev();
      }
    }

    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [isActive, tour]);

  return {
    isActive,
    currentStep,
    currentStepIndex,
    totalSteps: steps.length,
    isLastStep,
    isMobile,
    targetRect,
    tooltipPosition,
    cardRef,
    onNext: tour.next,
    onPrev: tour.prev,
    onSkip: tour.skip,
  };
}
