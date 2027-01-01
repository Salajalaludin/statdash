import { useCallback, useEffect, useState } from "react";
import { AlertTriangle, LoaderCircle } from "lucide-react";
import { demoAnalysis } from "../lib/demo";
import type { AnalysisResult } from "../types";
import { Dashboard } from "./Dashboard";
import { Band } from "./ui";

/** The static demo opens straight on the dashboard with precomputed results. */
export function DemoApp() {
  const [analysis, setAnalysis] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState("");
  const load = useCallback(() => {
    setError("");
    demoAnalysis("pearson").then(setAnalysis, (e: Error) =>
      setError(e.message),
    );
  }, []);
  useEffect(load, [load]);
  if (analysis) return <Dashboard initial={analysis} onClose={load} />;
  return (
    <div className="shell entry">
      <Band sheet="Demo" />
      <main className="content">
        {error ? (
          <>
            <div className="error-banner" role="alert">
              <AlertTriangle size={17} aria-hidden="true" />
              {error}
            </div>
            <p>
              <button className="btn" onClick={load}>
                Try again
              </button>
            </p>
          </>
        ) : (
          <div className="loading-line" role="status">
            <LoaderCircle className="spin" size={16} aria-hidden="true" />
            Loading the demo…
          </div>
        )}
      </main>
    </div>
  );
}
