import { useCallback, useState } from 'react'
import { TOUR_STEPS } from '../steps'
import { getTourState, setTourCompleted } from '../storage'
import type { TourStep } from '../types'

export function useTour() {
  const [isActive, setIsActive] = useState(false)
  const [currentStepIndex, setCurrentStepIndex] = useState(0)

  const startTour = useCallback(() => {
    setCurrentStepIndex(0)
    setIsActive(true)
  }, [])

  const endTour = useCallback(() => {
    setIsActive(false)
  }, [])

  const finishTour = useCallback(() => {
    setTourCompleted()
    setIsActive(false)
  }, [])

  const next = useCallback(() => {
    setCurrentStepIndex((index) => {
      if (index >= TOUR_STEPS.length - 1) {
        setTourCompleted()
        setIsActive(false)
        return index
      }
      return index + 1
    })
  }, [])

  const prev = useCallback(() => {
    setCurrentStepIndex((index) => Math.max(0, index - 1))
  }, [])

  const skip = useCallback(() => {
    finishTour()
  }, [finishTour])

  const goTo = useCallback((index: number) => {
    setCurrentStepIndex(Math.min(Math.max(0, index), TOUR_STEPS.length - 1))
  }, [])

  return {
    isActive,
    currentStepIndex,
    steps: TOUR_STEPS,
    currentStep: TOUR_STEPS[currentStepIndex] as TourStep | undefined,
    hasCompletedTour: () => getTourState()?.completed ?? false,
    startTour,
    endTour,
    next,
    prev,
    skip,
    goTo,
  }
}
