import { api } from "./client";

export type DeploymentStatus =
  | "PENDING"
  | "QUEUED"
  | "PULLING"
  | "BUILDING"
  | "DEPLOYING"
  | "RUNNING"
  | "FAILED"
  | "STOP_REQUESTED"
  | "STOPPED"
  | "RESTART_REQUESTED";

export const IN_PROGRESS_STATUSES: DeploymentStatus[] = [
  "PENDING",
  "QUEUED",
  "PULLING",
  "BUILDING",
  "DEPLOYING",
  "RESTART_REQUESTED",
  "STOP_REQUESTED",
];

export interface Deployment {
  id: number;
  tenant_id: number;
  slug: string;
  image: string;
  container_id: string | null;
  status: DeploymentStatus;
  error_message: string | null;
  env_vars: Record<string, string>;
  memory_limit: string | null;
  cpu_limit: number | null;
  created_at: string;
  updated_at: string;
}

export interface DeploymentCreateResponse {
  id: number;
  status: DeploymentStatus;
}

export interface DeploymentCreate {
  slug: string;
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
  api.post<DeploymentCreateResponse>("/deployments", data).then((r) => r.data);

export const stopDeployment = (id: number) =>
  api.post(`/deployments/${id}/stop`);

export const restartDeployment = (id: number) =>
  api.post(`/deployments/${id}/restart`);

export const deleteDeployment = (id: number) =>
  api.delete(`/deployments/${id}`);
