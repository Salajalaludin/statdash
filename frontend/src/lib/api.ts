import type { AnalysisConfig, ApiEnvelope, SemanticType } from "../types";

export const API = import.meta.env.VITE_API_URL ?? "";

export const defaultConfig: AnalysisConfig = {
  selectedColumns: [],
  excludedColumns: [],
  significanceLevel: 0.05,
  correlationMethod: "pearson",
  normalitySampleLimit: 5000,
  randomSeed: 42,
  topCategories: 10,
  missingStrategy: "available_case",
};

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
