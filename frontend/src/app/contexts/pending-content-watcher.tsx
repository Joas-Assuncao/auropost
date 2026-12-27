import { useEffect, useRef } from 'react'
import { useRouterState } from '@tanstack/react-router'
import { useTranslation } from 'react-i18next'
import { useContent } from '@services/content/hooks/use-content'
import { usePendingContent } from './use-pending-content'
import { useToast } from './use-toast'

function Watcher({ contentId }: { contentId: string }) {
  const { t } = useTranslation('content')
  const { clearPendingContent } = usePendingContent()
  const { showToast } = useToast()
  const { isComplete, hasFailed } = useContent(contentId)
  const currentPath = useRouterState({ select: (s) => s.location.pathname })
  const notified = useRef(false)

  useEffect(() => {
    if (notified.current) return
    if (currentPath.includes('/content/generate')) return

    if (isComplete) {
      notified.current = true
      showToast({ message: t('toast.generatedTitle'), description: t('toast.generatedDescription'), variant: 'success' })
      clearPendingContent()
    } else if (hasFailed) {
      notified.current = true
      showToast({ message: t('toast.failedTitle'), description: t('toast.failedDescription'), variant: 'error' })
      clearPendingContent()
    }
  }, [isComplete, hasFailed, currentPath, showToast, clearPendingContent, t])

  return null
}

export function PendingContentWatcher() {
  const { pendingContentId } = usePendingContent()
  if (!pendingContentId) return null
  return <Watcher contentId={pendingContentId} />
}
