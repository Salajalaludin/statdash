import { AlertTriangle, Database, Info, Table2 } from "lucide-react";
import type { DatasetProfile } from "../types";
import { CardHead, Metric, PageTitle, fmt } from "../components/ui";

export function Quality({ profile }: { profile: DatasetProfile }) {
  const severe = profile.warnings.filter((w) => w.severity !== "info").length;
  const notices = profile.warnings.length - severe;
  const valid = profile.rows * profile.columns - profile.missingCells;
  const completeness =
    profile.rows * profile.columns
      ? (valid / (profile.rows * profile.columns)) * 100
      : 100;
  return (
    <>
      <PageTitle
        title="Data quality"
        desc="Completeness, consistency, parse validity, and transparent warnings."
      />
      <div className="metrics">
        <Metric
          icon={<AlertTriangle />}
          label="WARNINGS"
          value={String(severe)}
          note="Review recommended"
          warn={severe > 0}
        />
        <Metric
          icon={<Info />}
          label="NOTICES"
          value={String(notices)}
          note="Context and exclusions"
        />
        <Metric
          icon={<Table2 />}
          label="DUPLICATES"
          value={profile.duplicates.toLocaleString()}
          note="Preserved, never deleted"
        />
        <Metric
          icon={<Database />}
          label="COMPLETENESS"
          value={`${fmt(completeness)}%`}
          note={`${valid.toLocaleString()} valid cells`}
        />
      </div>
      <div className="card table-card">
        <CardHead
          title="Column diagnostics"
          sub="Missingness, uniqueness, parse validity, and warnings"
        />
        <table>
          <thead>
            <tr>
              <th>Column</th>
              <th>Type</th>
              <th>Valid</th>
              <th>Missing</th>
              <th>Unique</th>
              <th>Invalid parse</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {profile.columnsProfile.map((c) => (
              <tr key={c.name}>
                <td>
                  <b>{c.name}</b>
                </td>
                <td>
                  <span className="type-pill">{c.type}</span>
                </td>
                <td>{c.valid.toLocaleString()}</td>
                <td>
                  {c.missing.toLocaleString()} ({fmt(c.missingPct)}%)
                </td>
                <td>{c.unique.toLocaleString()}</td>
                <td>{c.invalidParse}</td>
                <td>
                  <span
                    className={`status ${c.warnings.length || c.missing ? "review" : "good"}`}
                  >
                    {c.warnings[0] ?? (c.missing ? "Missing values" : "Ready")}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
