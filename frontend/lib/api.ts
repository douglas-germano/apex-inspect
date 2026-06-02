"use client";

import type { User } from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const API_PREFIX = "/api/v1";

export function getToken() {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("apex_token");
}

export function getStoredUser(): User | null {
  if (typeof window === "undefined") return null;
  const value = localStorage.getItem("apex_user");
  return value ? JSON.parse(value) : null;
}

export function logout() {
  localStorage.removeItem("apex_token");
  localStorage.removeItem("apex_user");
  window.location.href = "/login";
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers = new Headers(init.headers);
  headers.set("Content-Type", "application/json");
  if (token) headers.set("Authorization", `Bearer ${token}`);

  let response: Response;
  try {
    response = await fetch(`${API_URL}${API_PREFIX}${path}`, { ...init, headers });
  } catch {
    throw new Error(`Não foi possível conectar à API em ${API_URL}`);
  }
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Erro inesperado" }));
    throw new Error(typeof error.detail === "string" ? error.detail : "Erro de validação");
  }
  return response.json();
}

export function downloadUrl(reportId: number) {
  return `${API_URL}${API_PREFIX}/reports/${reportId}/download`;
}
