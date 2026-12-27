import { useDashboardModel } from './model';
import { DashboardView } from './view';

export function DashboardPage() {
  const model = useDashboardModel();
  return <DashboardView {...model} />;
}
