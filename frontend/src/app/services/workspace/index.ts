import { httpClient } from '@services/http-client';
import type { CreateWorkspaceInput, UpdateWorkspaceInput, Workspace, WorkspaceDetail } from './types';

export const workspaceService = {
  list,
  get,
  create,
  update,
};

async function list(): Promise<Workspace[]> {
  const { data } = await httpClient.get<{ workspaces: Workspace[] }>('/workspaces');
  return data.workspaces;
}

async function get(id: string): Promise<WorkspaceDetail> {
  const { data } = await httpClient.get<WorkspaceDetail>(`/workspaces/${id}`);
  return data;
}

async function create(input: CreateWorkspaceInput): Promise<Workspace> {
  const { data } = await httpClient.post<Workspace>('/workspaces', input);
  return data;
}

async function update(id: string, input: UpdateWorkspaceInput): Promise<Workspace> {
  const { data } = await httpClient.patch<Workspace>(`/workspaces/${id}`, input);
  return data;
}
