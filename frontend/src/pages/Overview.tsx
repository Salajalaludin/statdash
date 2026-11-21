import { AlertTriangle, ArrowRight, Check, Info } from "lucide-react";
import type { AnalysisResult } from "../types";
import { Histogram } from "../components/charts";
import {
  CardHead,
  DataTable,
  Figures,
  PageTitle,
  TypeLabel,
  fmt,
} from "../components/ui";

export function Overview({
  analysis,
  onTab,
}: {
  analysis: AnalysisResult;
  onTab: (tab: string) => void;
}) {
  const p = analysis.profile;
  const excluded = analysis.config.excludedColumns;
  const missing = p.columnsProfile
    .filter((c) => c.missing)
    .sort((a, b) => b.missingPct - a.missingPct);
  const cells = p.rows * p.columns;
  const first = analysis.distributions[0];
  return (
    <>
      <PageTitle
        title="Overview"
        desc="What was read, what is excluded, and what needs a look before you trust the results."
      />
      <p className="status-line">
        <Check size={16} aria-hidden="true" />
        <b>Analysis complete</b>
        <span>
          {analysis.filter
            ? `${p.rows.toLocaleString()} of ${analysis.filter.rowsBefore.toLocaleString()} rows after filtering`
            : `${p.rows.toLocaleString()} rows`}{" "}
          · {p.analyzedAt}
        </span>
        <button className="link-btn" onClick={() => onTab("Schema review")}>
          Review schema <ArrowRight size={14} aria-hidden="true" />
        </button>
      </p>
      <Figures
        items={[
          {
            label: "Rows",
            value: p.rows.toLocaleString(),
            note: `${p.duplicates.toLocaleString()} duplicates`,
            warn: p.duplicates > 0,
          },
          {
            label: "Columns",
            value: String(p.columns),
            note: excluded.length
              ? `${excluded.length} excluded`
              : "None excluded",
          },
          {
            label: "Missing cells",
            value: p.missingCells.toLocaleString(),
            note: `${fmt(cells ? (p.missingCells / cells) * 100 : 0)}% of all cells`,
            warn: p.missingCells > 0,
          },
          { label: "Memory", value: p.memory, note: "In-memory estimate" },
        ]}
      />
      <div className="overview-grid">
        <section className="panel">
          <CardHead title="Data quality" sub={`${p.warnings.length} findings`}>
            <button className="link-btn" onClick={() => onTab("Data quality")}>
              All findings <ArrowRight size={14} aria-hidden="true" />
            </button>
          </CardHead>
          {p.warnings.length ? (
            <ul className="finding-list">
              {p.warnings.slice(0, 5).map((w, i) => (
                <li key={`${w.code}-${i}`} className={w.severity}>
                  {w.severity === "info" ? (
                    <Info size={16} aria-hidden="true" />
                  ) : (
                    <AlertTriangle size={16} aria-hidden="true" />
                  )}
                  <p>
                    <b>{w.title}</b>
                    <span>{w.detail}</span>
                  </p>
                </li>
              ))}
            </ul>
          ) : (
            <p className="empty-compact">
              <Check size={16} aria-hidden="true" /> No findings.
            </p>
          )}
        </section>
        <section className="panel">
          <CardHead title="Columns" sub="Type as analysed" />
          <ul className="column-list">
            {p.columnsProfile.map((c) => (
              <li
                key={c.name}
                className={excluded.includes(c.name) ? "is-excluded" : ""}
              >
                <span className="col-name">{c.name}</span>
                <TypeLabel type={c.type} excluded={excluded.includes(c.name)} />
              </li>
            ))}
          </ul>
        </section>
        <section className="panel">
          <CardHead title="Missing values" sub="Share missing, by column">
            <span className="tag">{missing.length} affected</span>
          </CardHead>
          {missing.length ? (
            <div className="meter-list">
              {missing.slice(0, 8).map((c) => (
                <div key={c.name}>
                  <span>{c.name}</span>
                  <i>
                    <b style={{ width: `${Math.max(1, c.missingPct)}%` }} />
                  </i>
                  <strong>{fmt(c.missingPct)}%</strong>
                </div>
              ))}
            </div>
          ) : (
            <p className="empty-compact">
              <Check size={16} aria-hidden="true" /> No missing values.
            </p>
          )}
        </section>
        <section className="panel">
          <CardHead
            title={first ? `${first.column} distribution` : "Distribution"}
            sub={
              first
                ? `n = ${first.valid_n.toLocaleString()} valid observations`
                : "No numeric columns"
            }
          />
          {first ? (
            <Histogram distribution={first} />
          ) : (
            <p className="empty-compact">No numeric column to plot.</p>
          )}
        </section>
      </div>
      <section className="panel">
        <CardHead title="Data preview" sub="Original values are preserved" />
        <DataTable
          rows={p.preview}
          columns={p.columnsProfile}
          excluded={excluded}
          totalRows={p.rows}
        />
      </section>
    </>
  );
}
