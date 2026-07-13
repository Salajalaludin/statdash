import { useMemo } from "react";
import {
  AlertTriangle,
  ArrowUp,
  Box,
  Check,
  ChevronDown,
  Database,
  Gauge,
  Info,
  RefreshCw,
  Table2,
} from "lucide-react";
import type { AnalysisResult } from "../types";
import { Histogram } from "../components/charts";
import { CardHead, DataTable, Metric, PageTitle, fmt } from "../components/ui";

export function Overview({
  analysis,
  onTab,
  onRerun,
}: {
  analysis: AnalysisResult;
  onTab: (tab: string) => void;
  onRerun: () => void;
}) {
  const p = analysis.profile;
  const typeCounts = useMemo(
    () =>
      p.columnsProfile.reduce<Record<string, number>>((acc, c) => {
        acc[c.type] = (acc[c.type] ?? 0) + 1;
        return acc;
      }, {}),
    [p],
  );
  const missing = p.columnsProfile
    .filter((c) => c.missing)
    .sort((a, b) => b.missingPct - a.missingPct);
  const first = analysis.distributions[0];
  return (
    <>
      <PageTitle
        title="Overview"
        desc="A data-driven snapshot of analysis readiness."
      >
        <button className="outline-btn" onClick={onRerun}>
          <RefreshCw size={15} /> Re-run analysis
        </button>
      </PageTitle>
      <div className="status-strip">
        <div>
          <Check size={17} />
        </div>
        <p>
          <b>Analysis complete</b>
          <span>
            {p.rows.toLocaleString()} rows · {p.analyzedAt}
          </span>
        </p>
        <button onClick={() => onTab("Schema review")}>
          View configuration <ArrowUp className="rotate" size={14} />
        </button>
      </div>
      <div className="metrics">
        <Metric
          icon={<Table2 />}
          label="ROWS"
          value={p.rows.toLocaleString()}
          note={`${p.duplicates.toLocaleString()} duplicates`}
          warn={p.duplicates > 0}
        />
        <Metric
          icon={<Box />}
          label="COLUMNS"
          value={String(p.columns)}
          note={`${Object.keys(typeCounts).length} semantic types`}
        />
        <Metric
          icon={<Database />}
          label="MISSING CELLS"
          value={p.missingCells.toLocaleString()}
          note={`${fmt(p.rows * p.columns ? (p.missingCells / (p.rows * p.columns)) * 100 : 0)}% of all cells`}
          warn={p.missingCells > 0}
        />
        <Metric
          icon={<Gauge />}
          label="MEMORY"
          value={p.memory}
          note="In-memory estimate"
        />
      </div>
      <div className="overview-grid">
        <section className="card quality-card">
          <CardHead
            title="Data quality"
            sub={`${p.warnings.length} transparent findings`}
          >
            <button onClick={() => onTab("Data quality")}>
              View all <ArrowUp className="rotate" size={14} />
            </button>
          </CardHead>
          <div className="warning-list">
            {p.warnings.slice(0, 4).map((w, i) => (
              <article key={`${w.code}-${i}`} className={w.severity}>
                <div>
                  {w.severity === "info" ? <Info /> : <AlertTriangle />}
                </div>
                <p>
                  <b>{w.title}</b>
                  <span>{w.detail}</span>
                </p>
                <ChevronDown size={17} />
              </article>
            ))}
          </div>
        </section>
        <section className="card">
          <CardHead
            title="Column types"
            sub="Inferred or user-overridden semantic types"
          />
          <div className="type-summary">
            {Object.entries(typeCounts).map(([type, count]) => (
              <p key={type}>
                <span>{type}</span>
                <b>{count}</b>
              </p>
            ))}
          </div>
          <button className="full-link" onClick={() => onTab("Schema review")}>
            Review detected schema <ArrowUp className="rotate" size={14} />
          </button>
        </section>
        <section className="card">
          <CardHead title="Missing values" sub="Percentage missing by column">
            <span className="tag">{missing.length} affected</span>
          </CardHead>
          <div className="missing-bars">
            {missing.length ? (
              missing.slice(0, 6).map((c, i) => (
                <div className="m-row" key={c.name}>
                  <span>{c.name}</span>
                  <div>
                    <i
                      style={{
                        width: `${Math.max(2, c.missingPct)}%`,
                        background: i === 0 ? "#ed704c" : "#edaa4c",
                      }}
                    />
                  </div>
                  <b>{fmt(c.missingPct)}%</b>
                </div>
              ))
            ) : (
              <div className="empty-compact">
                <Check />
                No missing values
              </div>
            )}
          </div>
        </section>
        <section className="card revenue-card">
          <CardHead
            title={`${first?.column ?? "Numeric"} distribution`}
            sub={`${first?.valid_n.toLocaleString() ?? 0} valid observations`}
          />
          <Histogram distribution={first} />
        </section>
      </div>
      <div className="card preview-card">
        <CardHead
          title="Data preview"
          sub={`First ${Math.min(100, p.preview.length)} rows · Original values are preserved`}
        />
        <DataTable rows={p.preview} />
      </div>
    </>
  );
}
