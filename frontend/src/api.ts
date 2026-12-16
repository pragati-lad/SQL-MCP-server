import type { ChatResponse, ChartResponse, StatusResponse } from "./types";

const BASE = "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.detail ?? `Request failed (${res.status})`);
  }
  return res.json();
}

export function sendMessage(message: string) {
  return request<ChatResponse>("/chat", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
}

export function generateChart() {
  return request<ChartResponse>("/chart", { method: "POST" });
}

export function resetConversation() {
  return request<StatusResponse>("/reset", { method: "POST" });
}

export function healthCheck() {
  return request<StatusResponse>("/health");
}
