import { useCallback, useState } from 'react'
import { PendingContentContext } from './pending-content-context'

export function PendingContentProvider({ children }: { children: React.ReactNode }) {
  const [pendingContentId, setPendingContentId] = useState<string | undefined>()

  const setPendingContent = useCallback((id: string) => setPendingContentId(id), [])
  const clearPendingContent = useCallback(() => setPendingContentId(undefined), [])

  return (
    <PendingContentContext.Provider value={{ pendingContentId, setPendingContent, clearPendingContent }}>
      {children}
    </PendingContentContext.Provider>
  )
}
