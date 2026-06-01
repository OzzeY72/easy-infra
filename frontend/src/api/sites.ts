import { api } from "./client";
import { DeploymentCreateResponse } from "./deployments";

export interface Site {
  id: number;
  tenant_id: number;
  name: string;
  slug: string;
  deployment_id: number | null;
  is_published: boolean;
  created_at: string;
  updated_at: string;
}

export interface SiteDetail extends Site {
  grapes_data: object | null;
  html: string | null;
  css: string | null;
}

export interface SiteCreate {
  name: string;
  slug: string;
}

export interface SiteSave {
  grapes_data: object;
  html: string;
  css: string;
}

export const listSites = () =>
  api.get<Site[]>("/sites").then((r) => r.data);

export const getSite = (id: number) =>
  api.get<SiteDetail>(`/sites/${id}`).then((r) => r.data);

export const createSite = (data: SiteCreate) =>
  api.post<Site>("/sites", data).then((r) => r.data);

export const saveSite = (id: number, data: SiteSave) =>
  api.put<Site>(`/sites/${id}`, data).then((r) => r.data);

export const publishSite = (id: number) =>
  api.post<DeploymentCreateResponse>(`/sites/${id}/publish`).then((r) => r.data);

export const deleteSite = (id: number) =>
  api.delete(`/sites/${id}`);
