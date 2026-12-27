import { createContext } from 'react'

export interface PendingContentContextValue {
  pendingContentId: string | undefined
  setPendingContent: (id: string) => void
  clearPendingContent: () => void
}

export const PendingContentContext = createContext<PendingContentContextValue | null>(null)
