import { api } from "./client";

export interface Deployment {
  id: number;
  tenant_id: number;
  image: string;
  container_id: string | null;
  subdomain: string;
  status: string;
  memory_limit: string | null;
  cpu_limit: number | null;
  created_at: string;
  updated_at: string;
}

export interface DeploymentCreate {
  image: string;
  env_vars?: Record<string, string>;
  memory_limit?: string;
  cpu_limit?: number;
}

export const listDeployments = () =>
  api.get<Deployment[]>("/deployments").then((r) => r.data);

export const getDeployment = (id: number) =>
  api.get<Deployment>(`/deployments/${id}`).then((r) => r.data);

export const createDeployment = (data: DeploymentCreate) =>
  api.post<Deployment>("/deployments", data).then((r) => r.data);

export const stopDeployment = (id: number) =>
  api.post(`/deployments/${id}/stop`);

export const deleteDeployment = (id: number) =>
  api.delete(`/deployments/${id}`);
