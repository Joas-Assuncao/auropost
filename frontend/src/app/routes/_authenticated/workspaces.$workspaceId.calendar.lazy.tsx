import { createLazyFileRoute } from '@tanstack/react-router';
import { CalendarPage } from '@pages/calendar';

export const Route = createLazyFileRoute('/_authenticated/workspaces/$workspaceId/calendar')({
  component: CalendarPage,
});
