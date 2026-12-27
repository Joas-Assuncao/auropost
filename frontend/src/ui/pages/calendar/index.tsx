import { useParams } from '@tanstack/react-router';
import { useCalendarPageModel } from './model';
import { CalendarView } from './view';

export function CalendarPage() {
  const { workspaceId } = useParams({
    from: '/_authenticated/workspaces/$workspaceId/calendar',
  });
  const model = useCalendarPageModel(workspaceId);
  return <CalendarView {...model} />;
}
