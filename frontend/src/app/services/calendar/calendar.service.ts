import { httpClient } from '@services/http-client';
import type { CalendarListResponse } from './types';

export const calendarService = {
  listByMonth,
};

async function listByMonth(
  workspaceId: string,
  year: number,
  month: number,
): Promise<CalendarListResponse> {
  const { data } = await httpClient.get<CalendarListResponse>(
    `/workspaces/${workspaceId}/calendar`,
    { params: { year, month } },
  );
  return data;
}
