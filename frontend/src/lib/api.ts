import type { ApiEnvelope, SemanticType } from "../types";

export const API = import.meta.env.VITE_API_URL ?? "";

/** Where users can get this deployment's source (AGPL-3.0, section 13). */
export const SOURCE_URL =
  import.meta.env.VITE_SOURCE_URL ||
  "https://github.com/Salajalaludin/statdash";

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

export const API_UNREACHABLE =
  "Can't reach the StatDash API. Check that the backend is running, then try again.";

/** fetch() that turns a dead backend into one readable message. */
export async function apiFetch(url: string, init?: RequestInit) {
  let response: Response;
  try {
    response = await fetch(`${API}${url}`, init);
  } catch {
    throw new Error(API_UNREACHABLE);
  }
  return response;
}

/** The message for a failed response: the API's own error, or why it could not answer. */
export function failureMessage(
  status: number,
  body: { error?: { message?: string } } | null,
  fallback = `Request failed (${status})`,
) {
  if (body?.error?.message) return body.error.message;
  // A proxy answering for a stopped backend: 502/503/504 without an API body.
  if (status === 502 || status === 503 || status === 504)
    return API_UNREACHABLE;
  return fallback;
}

export async function jsonRequest<T>(
  url: string,
  init?: RequestInit,
): Promise<T> {
  const response = await apiFetch(url, init);
  const body = await response.json().catch(() => null);
  if (!response.ok || !body?.success) {
    throw new Error(failureMessage(response.status, body));
  }
  return (body as ApiEnvelope<T>).data;
}
