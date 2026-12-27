import { useContext } from 'react'
import { PendingContentContext } from './pending-content-context'

export function usePendingContent() {
  const ctx = useContext(PendingContentContext)
  if (!ctx) throw new Error('usePendingContent must be used within PendingContentProvider')
  return ctx
}
