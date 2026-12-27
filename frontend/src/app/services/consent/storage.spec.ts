import { describe, it, expect, beforeEach } from 'vitest'
import { getStoredConsent, setStoredConsent, clearStoredConsent } from './storage'

beforeEach(() => {
  localStorage.clear()
})

describe('setStoredConsent / getStoredConsent', () => {
  it('persists and retrieves consent with necessary always true', () => {
    setStoredConsent({ functional: true, analytics: false })

    const result = getStoredConsent()

    expect(result?.categories).toEqual({ necessary: true, functional: true, analytics: false })
  })

  it('returns null when no consent stored', () => {
    expect(getStoredConsent()).toBeNull()
  })

  it('returns null when stored version differs', () => {
    localStorage.setItem(
      'auropost.cookie-consent',
      JSON.stringify({ categories: { necessary: true, functional: true, analytics: true }, version: 99, timestamp: '' }),
    )

    expect(getStoredConsent()).toBeNull()
  })

  it('returns null when stored value is malformed', () => {
    localStorage.setItem('auropost.cookie-consent', 'not-json')

    expect(getStoredConsent()).toBeNull()
  })
})

describe('clearStoredConsent', () => {
  it('removes stored consent', () => {
    setStoredConsent({ functional: true, analytics: true })
    clearStoredConsent()

    expect(getStoredConsent()).toBeNull()
  })
})
