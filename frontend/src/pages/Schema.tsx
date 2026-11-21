import { useState } from "react";
import { LoaderCircle } from "lucide-react";
import type {
  AnalysisConfig,
  AnalysisResult,
  DatasetProfile,
  SemanticType,
} from "../types";
import { jsonRequest } from "../lib/api";
import { PageTitle } from "../components/ui";
import { SchemaTable } from "../components/SchemaTable";

export function Schema({
  profile,
  config,
  onUpdated,
}: {
  profile: DatasetProfile;
  config: AnalysisConfig;
  onUpdated: (analysis: AnalysisResult) => void;
}) {
  const [overrides, setOverrides] = useState<Record<string, SemanticType>>({});
  const [excluded, setExcluded] = useState<string[]>(config.excludedColumns);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const apply = async () => {
    setBusy(true);
    setError("");
    try {
      await jsonRequest(`/api/v1/sessions/${profile.sessionId}/schema`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ overrides, excluded }),
      });
      const result = await jsonRequest<AnalysisResult>(
        `/api/v1/sessions/${profile.sessionId}/analysis`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ...config, excludedColumns: excluded }),
        },
      );
      onUpdated(result);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  };
  return (
    <>
      <PageTitle
        title="Schema review"
        desc="Confirm semantic types and exclude columns. Applying reruns the analysis."
      >
        <button className="btn primary" onClick={apply} disabled={busy}>
          {busy && (
            <LoaderCircle className="spin" size={16} aria-hidden="true" />
          )}
          Apply schema
        </button>
      </PageTitle>
      {error && (
        <div className="error-banner" role="alert">
          {error}
        </div>
      )}
      <section className="panel">
        <SchemaTable
          columns={profile.columnsProfile}
          overrides={overrides}
          excluded={excluded}
          onOverride={(name, type) =>
            setOverrides({ ...overrides, [name]: type })
          }
          onExclude={(name, out) =>
            setExcluded(
              out ? [...excluded, name] : excluded.filter((x) => x !== name),
            )
          }
        />
      </section>
    </>
  );
}
