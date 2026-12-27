export type ConsentCategories = {
  necessary: true
  functional: boolean
  analytics: boolean
}

type ConsentState = {
  categories: ConsentCategories
  version: number
  timestamp: string
}

const CONSENT_KEY = 'auropost.cookie-consent'
const CONSENT_VERSION = 1

const storage = ((): Storage | null => {
  try {
    if (typeof window === 'undefined' || !window.localStorage) return null
    return window.localStorage
  } catch {
    return null
  }
})()

export function getStoredConsent(): ConsentState | null {
  try {
    const raw = storage?.getItem(CONSENT_KEY)
    if (!raw) return null
    const parsed: ConsentState = JSON.parse(raw)
    if (parsed.version !== CONSENT_VERSION) return null
    return parsed
  } catch {
    return null
  }
}

export function setStoredConsent(categories: Omit<ConsentCategories, 'necessary'>): void {
  try {
    const state: ConsentState = {
      categories: { necessary: true, ...categories },
      version: CONSENT_VERSION,
      timestamp: new Date().toISOString(),
    }
    storage?.setItem(CONSENT_KEY, JSON.stringify(state))
  } catch {
    /* noop */
  }
}

export function clearStoredConsent(): void {
  try {
    storage?.removeItem(CONSENT_KEY)
  } catch {
    /* noop */
  }
}
