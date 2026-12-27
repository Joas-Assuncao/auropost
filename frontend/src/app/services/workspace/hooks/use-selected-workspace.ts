import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { useNavigate, useRouterState } from '@tanstack/react-router';
import { useWorkspaces } from './use-workspaces';
import { tokenStore } from '@services/auth/token-store';
import type { Workspace } from '../types';

const STORAGE_KEY_PREFIX = 'auropost.selectedWorkspaceId';

function storageKey(): string | null {
  const sub = tokenStore.getSub();
  return sub ? `${STORAGE_KEY_PREFIX}:${sub}` : null;
}

function getStoredId(): string | null {
  try {
    const key = storageKey();
    return key ? localStorage.getItem(key) : null;
  } catch {
    return null;
  }
}

function storeId(id: string) {
  try {
    const key = storageKey();
    if (key) localStorage.setItem(key, id);
  } catch {
    // localStorage unavailable (e.g. private mode quota exceeded) — silently ignore
  }
}

function clearStoredId() {
  try {
    const key = storageKey();
    if (key) localStorage.removeItem(key);
  } catch {
    // localStorage unavailable — silently ignore
  }
}

interface SelectedWorkspaceContextValue {
  selectedWorkspaceId: string | null;
  setSelectedWorkspaceId: (id: string) => void;
  workspaces: Workspace[];
  isLoading: boolean;
}

export const SelectedWorkspaceContext = createContext<SelectedWorkspaceContextValue | null>(null);

export function useSelectedWorkspaceProvider() {
  const { workspaces, isLoading } = useWorkspaces();
  const navigate = useNavigate();
  const currentPath = useRouterState({ select: (s) => s.location.pathname });
  const [selectedWorkspaceId, setSelectedWorkspaceIdState] = useState<string | null>(() =>
    getStoredId(),
  );

  // Sync from URL when on a workspace-scoped route
  useEffect(() => {
    const match = currentPath.match(/^\/workspaces\/([^/]+)\//);
    if (match) {
      const idFromUrl = match[1];
      // Read latest state via functional update to avoid stale closure
      setSelectedWorkspaceIdState((prev) => {
        if (idFromUrl !== prev) {
          storeId(idFromUrl);
          return idFromUrl;
        }
        return prev;
      });
    }
  }, [currentPath]);

  // Default to first workspace if nothing stored, or reset + redirect if stored ID is stale
  useEffect(() => {
    if (isLoading) return;

    if (workspaces.length === 0) {
      if (selectedWorkspaceId) {
        setSelectedWorkspaceIdState(null);
        clearStoredId();
      }
      return;
    }

    const isValid = selectedWorkspaceId && workspaces.some((w) => w.id === selectedWorkspaceId);
    if (!isValid) {
      const firstId = workspaces[0].id;
      setSelectedWorkspaceIdState(firstId);
      storeId(firstId);

      // If currently on a workspace-scoped URL with the stale ID, redirect to the valid one
      const urlMatch = currentPath.match(/^\/workspaces\/([^/]+)(\/.*)?$/);
      if (urlMatch && urlMatch[1] !== firstId) {
        const rest = urlMatch[2] ?? '';
        navigate({ to: `/workspaces/${firstId}${rest}` as never, replace: true });
      }
    }
  }, [isLoading, workspaces, selectedWorkspaceId, currentPath, navigate]);

  const setSelectedWorkspaceId = useCallback(
    (newId: string) => {
      const prevId = selectedWorkspaceId;
      setSelectedWorkspaceIdState(newId);
      storeId(newId);

      if (prevId) {
        const match = currentPath.match(/^\/workspaces\/[^/]+(\/.*)?$/);
        if (match) {
          const rest = match[1] ?? '';
          navigate({ to: `/workspaces/${newId}${rest}` as never });
        }
      }
    },
    [selectedWorkspaceId, currentPath, navigate],
  );

  return { selectedWorkspaceId, setSelectedWorkspaceId, workspaces, isLoading };
}

export function useSelectedWorkspace(): SelectedWorkspaceContextValue {
  const ctx = useContext(SelectedWorkspaceContext);
  if (!ctx) throw new Error('useSelectedWorkspace must be used inside SelectedWorkspaceProvider');
  return ctx;
}
