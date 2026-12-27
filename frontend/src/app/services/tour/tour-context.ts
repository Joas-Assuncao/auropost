import { createContext, useContext } from 'react'
import type { useTour } from './hooks/use-tour'

type TourContextValue = ReturnType<typeof useTour>

const noop = () => {}

const FALLBACK_TOUR_CONTEXT: TourContextValue = {
  isActive: false,
  currentStepIndex: 0,
  steps: [],
  currentStep: undefined,
  hasCompletedTour: () => true,
  startTour: noop,
  endTour: noop,
  next: noop,
  prev: noop,
  skip: noop,
  goTo: noop,
}

export const TourContext = createContext<TourContextValue | null>(null)

export function useTourContext(): TourContextValue {
  return useContext(TourContext) ?? FALLBACK_TOUR_CONTEXT
}
