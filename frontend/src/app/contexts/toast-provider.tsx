import { useCallback, useState } from 'react'
import { createPortal } from 'react-dom'
import { Toast } from '@/component-registry'
import type { ToastProps } from '@/component-registry'
import { ToastContext } from './toast-context'

interface ToastItem extends ToastProps {
  id: number
}

let nextId = 0

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [toasts, setToasts] = useState<ToastItem[]>([])

  const removeToast = useCallback((id: number) => {
    setToasts((prev) => prev.filter((t) => t.id !== id))
  }, [])

  const showToast = useCallback((props: Omit<ToastItem, 'id' | 'onClose'>) => {
    const id = nextId++
    setToasts((prev) => [...prev, { ...props, id }])
    setTimeout(() => removeToast(id), 5000)
  }, [removeToast])

  return (
    <ToastContext.Provider value={{ showToast }}>
      {children}
      {createPortal(
        <div className="fixed bottom-6 right-6 z-50 flex flex-col gap-3">
          {toasts.map((toast) => (
            <Toast
              key={toast.id}
              message={toast.message}
              description={toast.description}
              variant={toast.variant}
              onClose={() => removeToast(toast.id)}
            />
          ))}
        </div>,
        document.body,
      )}
    </ToastContext.Provider>
  )
}
