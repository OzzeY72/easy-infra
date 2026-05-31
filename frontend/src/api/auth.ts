import { api } from "./client";

export interface Tenant {
  id: number;
  slug: string;
  name: string;
  email: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export const register = (data: {
  slug: string;
  name: string;
  email: string;
  password: string;
}) => api.post<Tenant>("/auth/register", data).then((r) => r.data);

export const login = (email: string, password: string) =>
  api
    .post<{ access_token: string; token_type: string }>("/auth/login", {
      email,
      password,
    })
    .then((r) => r.data);

export const getMe = () => api.get<Tenant>("/tenants/me").then((r) => r.data);
