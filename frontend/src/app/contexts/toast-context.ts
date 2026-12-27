import { createContext } from 'react'
import type { ToastProps } from '@/component-registry'

interface ToastItem extends ToastProps {
  id: number
}

export interface ToastContextValue {
  showToast: (props: Omit<ToastItem, 'id' | 'onClose'>) => void
}

export const ToastContext = createContext<ToastContextValue | null>(null)
