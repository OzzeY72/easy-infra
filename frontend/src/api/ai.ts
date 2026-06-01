import { api } from "./client";

export interface GenerateResponse {
  html: string;
  css: string;
}

export const generateSite = (prompt: string) =>
  api
    .post<GenerateResponse>("/ai/generate", { prompt })
    .then((r) => r.data);
