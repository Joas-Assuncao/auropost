import { httpClient } from '@services/http-client';
import type {
  CreateScheduleRequest,
  Schedule,
  ScheduleDetail,
  ScheduleListResponse,
  UpdateScheduleRequest,
} from './types';

export const scheduleService = {
  listByWorkspace,
  getById,
  create,
  update,
  approve,
  reject,
  cancel,
  reactivate,
};

async function listByWorkspace(workspaceId: string): Promise<ScheduleListResponse> {
  const { data } = await httpClient.get<ScheduleListResponse>(
    `/workspaces/${workspaceId}/schedules`,
  );
  return data;
}

async function getById(scheduleId: string): Promise<ScheduleDetail> {
  const { data } = await httpClient.get<ScheduleDetail>(`/schedules/${scheduleId}`);
  return data;
}

async function create(workspaceId: string, payload: CreateScheduleRequest): Promise<Schedule> {
  const { data } = await httpClient.post<Schedule>(
    `/workspaces/${workspaceId}/schedules`,
    payload,
  );
  return data;
}

async function update(scheduleId: string, payload: UpdateScheduleRequest): Promise<Schedule> {
  const { data } = await httpClient.patch<Schedule>(`/schedules/${scheduleId}`, payload);
  return data;
}

async function approve(scheduleId: string): Promise<Schedule> {
  const { data } = await httpClient.post<Schedule>(`/schedules/${scheduleId}/approve`);
  return data;
}

async function reject(scheduleId: string): Promise<Schedule> {
  const { data } = await httpClient.post<Schedule>(`/schedules/${scheduleId}/reject`);
  return data;
}

async function cancel(scheduleId: string): Promise<{ id: string; status: string }> {
  const { data } = await httpClient.delete<{ id: string; status: string }>(
    `/schedules/${scheduleId}`,
  );
  return data;
}

async function reactivate(scheduleId: string): Promise<Schedule> {
  const { data } = await httpClient.post<Schedule>(`/schedules/${scheduleId}/reactivate`);
  return data;
}
