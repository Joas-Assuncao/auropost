import { useTourContext } from '@services/tour/tour-context';
import { TopBarView } from './view';

interface TopBarProps {
  hasUnreadNotifications?: boolean;
  onMenuClick: () => void;
}

export function TopBar({ hasUnreadNotifications = true, onMenuClick }: TopBarProps) {
  const { startTour } = useTourContext();

  function handleNotificationsClick() {
    // placeholder — notifications panel will be implemented in a future story
  }

  return (
    <TopBarView
      onNotificationsClick={handleNotificationsClick}
      hasUnreadNotifications={hasUnreadNotifications}
      onMenuClick={onMenuClick}
      onTourClick={startTour}
    />
  );
}
