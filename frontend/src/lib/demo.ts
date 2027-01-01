import type { AnalysisConfig, AnalysisResult } from "../types";
import { SOURCE_URL } from "./api";

/** True only in the static demo build (`npm run build:demo`), which has no API. */
export const DEMO = import.meta.env.MODE === "demo";

export const RUN_URL = `${SOURCE_URL}#quick-start`;

export const demoUrl = (file: string) =>
  `${import.meta.env.BASE_URL}demo/${file}`;

/** Load a file that scripts/build_demo.py generated with the real API. */
export async function demoFetch(file: string) {
  const response = await fetch(demoUrl(file)).catch(() => null);
  if (!response?.ok)
    throw new Error(
      "Couldn't load the demo file. Check your connection and try again.",
    );
  return response;
}

export async function demoAnalysis(
  method: AnalysisConfig["correlationMethod"],
): Promise<AnalysisResult> {
  return (await demoFetch(`${method}/analysis.json`)).json();
}
