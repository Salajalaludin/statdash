import type { ApiEnvelope, SemanticType } from "../types";

export const API = import.meta.env.VITE_API_URL ?? "";

export const semanticTypes: SemanticType[] = [
  "Numeric continuous",
  "Numeric discrete",
  "Categorical",
  "Boolean",
  "Datetime",
  "Identifier",
  "Free text",
  "Unsupported or mixed",
];

export async function jsonRequest<T>(
  url: string,
  init?: RequestInit,
): Promise<T> {
  const response = await fetch(`${API}${url}`, init);
  const body = await response.json().catch(() => null);
  if (!response.ok || !body?.success) {
    throw new Error(
      body?.error?.message ?? `Request failed (${response.status})`,
    );
  }
  return (body as ApiEnvelope<T>).data;
}
