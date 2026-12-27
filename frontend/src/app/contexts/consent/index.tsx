import { useCallback, useState, type ReactNode } from 'react'
import { ConsentContext } from './consent-context'
import {
  getStoredConsent,
  setStoredConsent,
  type ConsentCategories,
} from '@app/services/consent/storage'

export { ConsentContext } from './consent-context'

export function ConsentProvider({ children }: { children: ReactNode }) {
  const stored = getStoredConsent()

  const [hasDecided, setHasDecided] = useState(stored !== null)
  const [categories, setCategories] = useState<ConsentCategories>(
    stored?.categories ?? { necessary: true, functional: false, analytics: false },
  )
  const [preferencesOpen, setPreferencesOpen] = useState(false)

  const save = useCallback((cats: Omit<ConsentCategories, 'necessary'>) => {
    setStoredConsent(cats)
    setCategories({ necessary: true, ...cats })
    setHasDecided(true)
    setPreferencesOpen(false)
  }, [])

  const acceptAll = useCallback(() => save({ functional: true, analytics: true }), [save])
  const rejectNonEssential = useCallback(() => save({ functional: false, analytics: false }), [save])
  const accept = useCallback((cats: Omit<ConsentCategories, 'necessary'>) => save(cats), [save])

  const openPreferences = useCallback(() => setPreferencesOpen(true), [])
  const closePreferences = useCallback(() => setPreferencesOpen(false), [])

  return (
    <ConsentContext.Provider
      value={{ hasDecided, categories, preferencesOpen, acceptAll, rejectNonEssential, accept, openPreferences, closePreferences }}
    >
      {children}
    </ConsentContext.Provider>
  )
}
