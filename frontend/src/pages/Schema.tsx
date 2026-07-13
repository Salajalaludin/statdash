import { useState } from "react";
import { Check, LoaderCircle } from "lucide-react";
import type {
  AnalysisConfig,
  AnalysisResult,
  DatasetProfile,
  SemanticType,
} from "../types";
import { jsonRequest, semanticTypes } from "../lib/api";
import { PageTitle } from "../components/ui";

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
        desc="Confirm semantic types and exclude columns before analysis."
      >
        <button className="primary-small" onClick={apply} disabled={busy}>
          {busy ? <LoaderCircle className="spin" /> : <Check />} Apply schema
        </button>
      </PageTitle>
      {error && (
        <div className="error-banner" role="alert">
          {error}
        </div>
      )}
      <div className="card table-card">
        <table>
          <thead>
            <tr>
              <th>Column</th>
              <th>Detected type</th>
              <th>Final type</th>
              <th>Examples</th>
              <th>Exclude</th>
            </tr>
          </thead>
          <tbody>
            {profile.columnsProfile.map((c) => (
              <tr key={c.name}>
                <td>
                  <b>{c.name}</b>
                </td>
                <td>{c.type}</td>
                <td>
                  <select
                    aria-label={`Type for ${c.name}`}
                    value={overrides[c.name] ?? c.type}
                    onChange={(e) =>
                      setOverrides({
                        ...overrides,
                        [c.name]: e.target.value as SemanticType,
                      })
                    }
                  >
                    {semanticTypes.map((t) => (
                      <option key={t}>{t}</option>
                    ))}
                  </select>
                </td>
                <td>{c.examples.join(", ") || "—"}</td>
                <td>
                  <input
                    aria-label={`Exclude ${c.name}`}
                    type="checkbox"
                    checked={excluded.includes(c.name)}
                    onChange={(e) =>
                      setExcluded(
                        e.target.checked
                          ? [...excluded, c.name]
                          : excluded.filter((x) => x !== c.name),
                      )
                    }
                  />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
