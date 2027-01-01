import { useState } from "react";
import { Dashboard } from "./components/Dashboard";
import { DemoApp } from "./components/DemoApp";
import { ImportReview } from "./components/ImportReview";
import { Welcome } from "./components/Welcome";
import { jsonRequest } from "./lib/api";
import { DEMO } from "./lib/demo";
import type { AnalysisResult, DatasetProfile } from "./types";

export default function App() {
  return DEMO ? <DemoApp /> : <LiveApp />;
}

function LiveApp() {
  const [analysis, setAnalysis] = useState<AnalysisResult | null>(null);
  const [pending, setPending] = useState<DatasetProfile | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const loadDemo = async () => {
    setLoading(true);
    setError("");
    try {
      setAnalysis(await jsonRequest<AnalysisResult>("/api/v1/demo/retail"));
    } catch (requestError) {
      setError((requestError as Error).message);
    } finally {
      setLoading(false);
    }
  };

  const upload = async (file: File, options: Record<string, string>) => {
    setLoading(true);
    setError("");
    try {
      const form = new FormData();
      form.append("file", file);
      Object.entries(options).forEach(([key, value]) => {
        if (value) form.append(key, value);
      });
      setPending(
        await jsonRequest<DatasetProfile>("/api/v1/uploads/preview", {
          method: "POST",
          body: form,
        }),
      );
    } catch (requestError) {
      setError((requestError as Error).message);
    } finally {
      setLoading(false);
    }
  };

  if (analysis) {
    return <Dashboard initial={analysis} onClose={() => setAnalysis(null)} />;
  }

  if (pending) {
    return (
      <ImportReview
        profile={pending}
        onComplete={(result) => {
          setPending(null);
          setAnalysis(result);
        }}
        onCancel={() => setPending(null)}
      />
    );
  }

  return (
    <Welcome
      onDemo={loadDemo}
      onUpload={upload}
      loading={loading}
      error={error}
    />
  );
}
