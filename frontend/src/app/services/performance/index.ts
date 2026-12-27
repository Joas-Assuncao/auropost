import { httpClient } from '@services/http-client';
import type { PerformanceOverview } from './types';

export const performanceService = {
  getOverview,
};

async function getOverview(workspaceId: string): Promise<PerformanceOverview> {
  const { data } = await httpClient.get<PerformanceOverview>(`/workspaces/${workspaceId}/performance`);
  return data;
}
