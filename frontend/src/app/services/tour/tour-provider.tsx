import { useEffect, type ReactNode } from 'react'
import { useTour } from './hooks/use-tour'
import { useOnboardingStatus } from '@services/onboarding/hooks/use-onboarding-status'
import { TourContext } from './tour-context'

const AUTO_START_DELAY_MS = 600

export function TourProvider({ children }: { children: ReactNode }) {
  const tour = useTour()
  const { status } = useOnboardingStatus()

  useEffect(() => {
    if (tour.hasCompletedTour()) return
    if (!status?.onboarding_completed) return
    const timeout = setTimeout(() => tour.startTour(), AUTO_START_DELAY_MS)
    return () => clearTimeout(timeout)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [status?.onboarding_completed])

  return <TourContext.Provider value={tour}>{children}</TourContext.Provider>
}
