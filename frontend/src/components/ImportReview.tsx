import { useState } from "react";
import { Activity, LoaderCircle } from "lucide-react";
import type { AnalysisResult, DatasetProfile, SemanticType } from "../types";
import { defaultConfig, jsonRequest, semanticTypes } from "../lib/api";
import { Brand, CardHead, DataTable, PageTitle } from "./ui";

export function ImportReview({
  profile,
  onComplete,
  onCancel,
}: {
  profile: DatasetProfile;
  onComplete: (analysis: AnalysisResult) => void;
  onCancel: () => void;
}) {
  const [overrides, setOverrides] = useState<Record<string, SemanticType>>({});
  const [excluded, setExcluded] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const analyze = async () => {
    setBusy(true);
    setError("");
    try {
      await jsonRequest(`/api/v1/sessions/${profile.sessionId}/schema`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ overrides, excluded }),
      });
      onComplete(
        await jsonRequest(`/api/v1/sessions/${profile.sessionId}/analysis`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ ...defaultConfig, excludedColumns: excluded }),
        }),
      );
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  };
  const cancel = async () => {
    setBusy(true);
    try {
      await jsonRequest(`/api/v1/sessions/${profile.sessionId}`, {
        method: "DELETE",
      });
    } catch {
      /* already expired */
    } finally {
      onCancel();
    }
  };
  return (
    <main className="review-page">
      <header className="welcome-head">
        <Brand />
        <button className="outline-btn" onClick={cancel} disabled={busy}>
          Cancel
        </button>
      </header>
      <section className="review-content">
        <PageTitle
          title="Review import and schema"
          desc={`${profile.filename} · ${profile.rows.toLocaleString()} rows · confirm before statistical analysis.`}
        >
          <button className="primary-small" onClick={analyze} disabled={busy}>
            {busy ? <LoaderCircle className="spin" /> : <Activity />} Run
            analysis
          </button>
        </PageTitle>
        {error && (
          <div className="error-banner" role="alert">
            {error}
          </div>
        )}
        <div className="card preview-card">
          <CardHead title="Data preview" sub="Original values are preserved" />
          <DataTable rows={profile.preview.slice(0, 10)} />
        </div>
        <div className="card table-card review-schema">
          <CardHead
            title="Detected schema"
            sub="Override types or exclude columns before analysis"
          />
          <table>
            <thead>
              <tr>
                <th>Column</th>
                <th>Detected</th>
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
      </section>
    </main>
  );
}
