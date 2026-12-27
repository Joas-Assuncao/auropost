import { describe, it, expect, beforeEach } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { I18nextProvider } from 'react-i18next'
import i18n from '@app/i18n'
import { ConsentProvider } from '@app/contexts/consent'
import { clearStoredConsent, getStoredConsent } from '@app/services/consent/storage'
import { CookieConsent } from '.'

function Wrapper({ children }: { children: React.ReactNode }) {
  return (
    <I18nextProvider i18n={i18n}>
      <ConsentProvider>{children}</ConsentProvider>
    </I18nextProvider>
  )
}

beforeEach(() => {
  localStorage.clear()
  clearStoredConsent()
})

describe('CookieConsent', () => {
  it('shows banner when no decision has been made', () => {
    render(<CookieConsent />, { wrapper: Wrapper })

    expect(screen.getByText(/cookie/i)).toBeTruthy()
  })

  it('hides banner after accepting all', () => {
    render(<CookieConsent />, { wrapper: Wrapper })

    fireEvent.click(screen.getByRole('button', { name: /accept all/i }))

    expect(screen.queryByText(/accept all/i)).toBeNull()
  })

  it('persists functional=true and analytics=true when accepting all', () => {
    render(<CookieConsent />, { wrapper: Wrapper })

    fireEvent.click(screen.getByRole('button', { name: /accept all/i }))

    const stored = getStoredConsent()
    expect(stored?.categories).toEqual({ necessary: true, functional: true, analytics: true })
  })

  it('persists functional=false and analytics=false when rejecting non-essential', () => {
    render(<CookieConsent />, { wrapper: Wrapper })

    fireEvent.click(screen.getByRole('button', { name: /reject non-essential/i }))

    const stored = getStoredConsent()
    expect(stored?.categories).toEqual({ necessary: true, functional: false, analytics: false })
  })

  it('opens preferences panel when customizing', () => {
    render(<CookieConsent />, { wrapper: Wrapper })

    fireEvent.click(screen.getByRole('button', { name: /customize/i }))

    expect(screen.getByRole('switch', { name: /functional/i })).toBeTruthy()
  })

  it('saves custom preferences from panel', () => {
    render(<CookieConsent />, { wrapper: Wrapper })

    fireEvent.click(screen.getByRole('button', { name: /customize/i }))

    const analyticsToggle = screen.getByRole('switch', { name: /analytics/i })
    fireEvent.click(analyticsToggle)

    fireEvent.click(screen.getByRole('button', { name: /save preferences/i }))

    const stored = getStoredConsent()
    expect(stored?.categories.analytics).toBe(true)
    expect(stored?.categories.functional).toBe(false)
  })

  it('does not show banner when consent was already given', () => {
    localStorage.setItem(
      'auropost.cookie-consent',
      JSON.stringify({ categories: { necessary: true, functional: true, analytics: true }, version: 1, timestamp: '' }),
    )

    render(<CookieConsent />, { wrapper: Wrapper })

    expect(screen.queryByText(/accept all/i)).toBeNull()
  })
})
