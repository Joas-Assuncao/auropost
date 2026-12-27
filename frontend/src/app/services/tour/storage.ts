type TourState = {
  completed: boolean
  version: number
  timestamp: string
}

const TOUR_KEY = 'auropost.tour'
const TOUR_VERSION = 1

const storage = ((): Storage | null => {
  try {
    if (typeof window === 'undefined' || !window.localStorage) return null
    return window.localStorage
  } catch {
    return null
  }
})()

export function getTourState(): TourState | null {
  try {
    const raw = storage?.getItem(TOUR_KEY)
    if (!raw) return null
    const parsed: TourState = JSON.parse(raw)
    if (parsed.version !== TOUR_VERSION) return null
    return parsed
  } catch {
    return null
  }
}

export function setTourCompleted(): void {
  try {
    const state: TourState = {
      completed: true,
      version: TOUR_VERSION,
      timestamp: new Date().toISOString(),
    }
    storage?.setItem(TOUR_KEY, JSON.stringify(state))
  } catch {
    /* noop */
  }
}

export function clearTourState(): void {
  try {
    storage?.removeItem(TOUR_KEY)
  } catch {
    /* noop */
  }
}
