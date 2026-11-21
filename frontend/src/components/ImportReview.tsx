import { useState } from "react";
import { LoaderCircle } from "lucide-react";
import type { AnalysisResult, DatasetProfile, SemanticType } from "../types";
import { jsonRequest } from "../lib/api";
import { Band, CardHead, DataTable, KeyPanel, PageTitle } from "./ui";
import { SchemaTable } from "./SchemaTable";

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
  const columns = profile.columnsProfile.map((c) => ({
    ...c,
    type: overrides[c.name] ?? c.type,
  }));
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
          body: JSON.stringify({ excludedColumns: excluded }),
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
    <div className="shell review">
      <Band
        sheet="Import review"
        actions={
          <button className="btn band-btn" onClick={cancel} disabled={busy}>
            Cancel
          </button>
        }
      >
        <b>{profile.filename}</b>
        <span className="band-muted">
          {profile.rows.toLocaleString()} rows · {profile.columns} columns
        </span>
      </Band>
      <main className="review-work">
        <div className="content">
          <PageTitle
            title="Review import and schema"
            desc="Nothing has been computed yet. Check that the file was read correctly, then confirm each column's type."
          >
            <button className="btn primary" onClick={analyze} disabled={busy}>
              {busy && (
                <LoaderCircle className="spin" size={16} aria-hidden="true" />
              )}
              Run analysis
            </button>
          </PageTitle>
          {error && (
            <div className="error-banner" role="alert">
              {error}
            </div>
          )}
          <section className="panel">
            <CardHead
              title="Data preview"
              sub="Original values, exactly as read"
            />
            <DataTable
              rows={profile.preview}
              columns={columns}
              excluded={excluded}
              totalRows={profile.rows}
              limit={10}
            />
          </section>
          <section className="panel">
            <CardHead
              title="Detected schema"
              sub="Override a type or exclude a column before analysis"
            />
            <SchemaTable
              columns={profile.columnsProfile}
              overrides={overrides}
              excluded={excluded}
              onOverride={(name, type) =>
                setOverrides({ ...overrides, [name]: type })
              }
              onExclude={(name, out) =>
                setExcluded(
                  out
                    ? [...excluded, name]
                    : excluded.filter((x) => x !== name),
                )
              }
            />
          </section>
        </div>
        <KeyPanel columns={columns} excluded={excluded} />
      </main>
    </div>
  );
}
