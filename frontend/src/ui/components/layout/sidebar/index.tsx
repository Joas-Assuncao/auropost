import { useAuth } from '@services/auth/hooks/use-auth';
import { useSelectedWorkspace } from '@services/workspace/hooks/use-selected-workspace';
import { useWorkspace } from '@services/workspace/hooks/use-workspace';
import { useLogoutMutation } from '@services/auth/hooks/use-logout';
import { useTourContext } from '@services/tour/tour-context';
import { SidebarView } from './view';


interface SidebarProps {
  isOpen: boolean;
  onClose: () => void;
}

function getUserInitials(email: string): string {
  const parts = email.split('@')[0].split(/[._-]/);
  return parts
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() ?? '')
    .join('');
}

export function Sidebar({ isOpen, onClose }: SidebarProps) {
  const { user } = useAuth();
  const { logout, isPending: isLoggingOut } = useLogoutMutation();
  const { selectedWorkspaceId, setSelectedWorkspaceId, workspaces, isLoading: workspacesLoading } = useSelectedWorkspace();
  const { workspace } = useWorkspace(selectedWorkspaceId ?? '');
  const tour = useTourContext();
  const email = user?.email ?? '';
  const selectedWorkspace = workspaces.find((w) => w.id === selectedWorkspaceId);
  const userName = selectedWorkspace?.name ?? email.split('@')[0] ?? 'User';
  const userInitials = getUserInitials(email);
  const logoUrl = workspace?.onboarding?.logo_url ?? null;
  const tourForcesOpen = tour.isActive && Boolean(tour.currentStep?.openSidebarOnMobile);

  return (
    <SidebarView
      userName={userName}
      userEmail={email}
      userInitials={userInitials}
      logoUrl={logoUrl}
      isOpen={isOpen || tourForcesOpen}
      onClose={onClose}
      workspaces={workspaces}
      selectedWorkspaceId={selectedWorkspaceId}
      onSelectWorkspace={setSelectedWorkspaceId}
      workspacesLoading={workspacesLoading}
      onLogout={logout}
      isLoggingOut={isLoggingOut}
    />
  );
}
