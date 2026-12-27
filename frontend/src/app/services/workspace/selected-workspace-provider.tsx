import type { ReactNode } from 'react';
import { SelectedWorkspaceContext, useSelectedWorkspaceProvider } from './hooks/use-selected-workspace';

interface Props {
  children: ReactNode;
}

export function SelectedWorkspaceProvider({ children }: Props) {
  const value = useSelectedWorkspaceProvider();
  return (
    <SelectedWorkspaceContext.Provider value={value}>
      {children}
    </SelectedWorkspaceContext.Provider>
  );
}
