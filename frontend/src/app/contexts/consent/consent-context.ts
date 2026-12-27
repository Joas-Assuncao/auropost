import { createContext } from 'react'
import type { ConsentCategories } from '@app/services/consent/storage'

export type ConsentContextValue = {
  hasDecided: boolean
  categories: ConsentCategories
  preferencesOpen: boolean
  acceptAll: () => void
  rejectNonEssential: () => void
  accept: (categories: Omit<ConsentCategories, 'necessary'>) => void
  openPreferences: () => void
  closePreferences: () => void
}

export const ConsentContext = createContext<ConsentContextValue | null>(null)
