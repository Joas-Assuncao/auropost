import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Link } from '@tanstack/react-router'
import { useConsent } from '@app/contexts/consent/use-consent'
import { cn } from '@lib/cn'

type T = (key: string) => string

export function CookieConsent() {
  const { hasDecided, preferencesOpen, acceptAll, rejectNonEssential, openPreferences } =
    useConsent()

  if (hasDecided && !preferencesOpen) return null

  if (preferencesOpen) return <PreferencesPanel />

  return <ConsentBanner onAcceptAll={acceptAll} onReject={rejectNonEssential} onCustomize={openPreferences} />
}

function ConsentBanner({
  onAcceptAll,
  onReject,
  onCustomize,
}: {
  onAcceptAll: () => void
  onReject: () => void
  onCustomize: () => void
}) {
  const { t: rawT } = useTranslation('consent')
  const t = rawT as unknown as T

  return (
    <div className="fixed bottom-0 inset-x-0 z-50 bg-surface-container border-t border-outline-variant shadow-lg">
      <div className="max-w-5xl mx-auto px-4 py-4 flex flex-col sm:flex-row items-start sm:items-center gap-4">
        <div className="flex-1 text-sm text-on-surface-variant leading-relaxed">
          <span className="font-medium text-on-surface">{t('title')} — </span>
          {t('description')}{' '}
          <Link to="/privacy-policy" className="text-primary underline underline-offset-2">
            {t('privacyLink')}
          </Link>
          .
        </div>
        <div className="flex flex-wrap gap-2 shrink-0">
          <button
            onClick={onCustomize}
            className="h-9 px-4 text-sm rounded-lg border border-outline-variant text-on-surface-variant hover:bg-surface-container-high transition-colors"
          >
            {t('customize')}
          </button>
          <button
            onClick={onReject}
            className="h-9 px-4 text-sm rounded-lg border border-outline-variant text-on-surface hover:bg-surface-container-high transition-colors"
          >
            {t('rejectNonEssential')}
          </button>
          <button
            onClick={onAcceptAll}
            className="h-9 px-4 text-sm rounded-lg bg-primary-container text-on-primary-container hover:bg-primary-container/90 transition-colors font-medium"
          >
            {t('acceptAll')}
          </button>
        </div>
      </div>
    </div>
  )
}

function PreferencesPanel() {
  const { t: rawT } = useTranslation('consent')
  const t = rawT as unknown as T
  const { categories, accept, closePreferences } = useConsent()

  const [functional, setFunctional] = useState(categories.functional)
  const [analytics, setAnalytics] = useState(categories.analytics)

  const handleSave = () => accept({ functional, analytics })

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center bg-black/40">
      <div className="w-full sm:max-w-lg bg-surface-container rounded-t-2xl sm:rounded-2xl shadow-xl border border-outline-variant p-6 space-y-5">
        <h2 className="text-lg font-semibold text-on-surface">{t('title')}</h2>

        <div className="space-y-4">
          <CategoryRow
            label={t('categories.necessary.label')}
            description={t('categories.necessary.description')}
            checked={true}
            disabled
          />
          <CategoryRow
            label={t('categories.functional.label')}
            description={t('categories.functional.description')}
            checked={functional}
            onChange={setFunctional}
          />
          <CategoryRow
            label={t('categories.analytics.label')}
            description={t('categories.analytics.description')}
            checked={analytics}
            onChange={setAnalytics}
          />
        </div>

        <div className="flex gap-2 justify-end pt-2">
          <button
            onClick={closePreferences}
            className="h-9 px-4 text-sm rounded-lg border border-outline-variant text-on-surface-variant hover:bg-surface-container-high transition-colors"
          >
            {t('rejectNonEssential')}
          </button>
          <button
            onClick={handleSave}
            className="h-9 px-4 text-sm rounded-lg bg-primary-container text-on-primary-container hover:bg-primary-container/90 transition-colors font-medium"
          >
            {t('savePreferences')}
          </button>
        </div>
      </div>
    </div>
  )
}

function CategoryRow({
  label,
  description,
  checked,
  disabled,
  onChange,
}: {
  label: string
  description: string
  checked: boolean
  disabled?: boolean
  onChange?: (v: boolean) => void
}) {
  return (
    <div className="flex items-start gap-3">
      <div className="pt-0.5">
        <button
          role="switch"
          aria-checked={checked}
          disabled={disabled}
          onClick={() => onChange?.(!checked)}
          className={cn(
            'relative inline-flex h-5 w-9 shrink-0 rounded-full border-2 border-transparent transition-colors',
            checked ? 'bg-primary-container' : 'bg-surface-container-highest',
            disabled && 'opacity-50 cursor-not-allowed',
            !disabled && 'cursor-pointer',
          )}
        >
          <span
            className={cn(
              'pointer-events-none inline-block h-4 w-4 rounded-full bg-on-primary-container shadow ring-0 transition-transform',
              checked ? 'translate-x-4' : 'translate-x-0',
              !checked && 'bg-on-surface-variant',
            )}
          />
        </button>
      </div>
      <div className="flex-1">
        <p className="text-sm font-medium text-on-surface">{label}</p>
        <p className="text-xs text-on-surface-variant leading-relaxed mt-0.5">{description}</p>
      </div>
    </div>
  )
}
