import { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import type {
  AnalysisConfig,
  AnalysisResult,
  CrosstabResult,
  CrosstabSpec,
} from "../types";
import { CardHead, Notice, PageTitle, fmt, fmtP } from "../components/ui";
import { DemoLock } from "../components/DemoLock";
import { DEMO } from "../lib/demo";

type View = "counts" | "row" | "column";

/** The same quotable sentence the reports print. */
export function crosstabSentence(item: CrosstabResult) {
  let text =
    item.method === "fisher"
      ? `${item.methodLabel}: p ${fmtP(item.pValue, true)}`
      : `${item.methodLabel}: χ²(${fmt(item.df?.[0])}) = ${fmt(item.statistic, 3)}, p ${fmtP(item.pValue, true)}`;
  if (item.pAdjusted != null)
    text += ` (adjusted p ${fmtP(item.pAdjusted, true)})`;
  if (item.effect)
    text += `; ${item.effect.name} = ${fmt(item.effect.value, 2)} (${item.effect.magnitude})`;
  if (item.oddsRatio)
    text += `; odds ratio = ${fmt(item.oddsRatio.estimate)} [${fmt(item.oddsRatio.lower)}, ${fmt(item.oddsRatio.upper)}]`;
  return `${text}; n = ${item.n?.toLocaleString()}.`;
}

/** Residual bands match two-sided p of 0.05, 0.01, and 0.001. */
function residualClass(z: number) {
  const size = Math.abs(z);
  const step = size >= 3.29 ? 4 : size >= 2.58 ? 3 : size >= 1.96 ? 2 : 0;
  return step ? `r-${z > 0 ? "neg" : "pos"}-${step}` : "";
}

function CrosstabCard({
  item,
  onRemove,
}: {
  item: CrosstabResult;
  onRemove: () => void;
}) {
  const [view, setView] = useState<View>("row");
  const title = `${item.row} × ${item.column}`;
  const remove = !DEMO && (
    <button
      className="btn"
      onClick={onRemove}
      aria-label={`Remove cross-tabulation ${title}`}
    >
      <Trash2 size={15} aria-hidden="true" /> Remove
    </button>
  );
  if (item.status !== "ok") {
    return (
      <section className="panel">
        <CardHead title={title} sub="Not run">
          {remove}
        </CardHead>
        <Notice tone="warning" title="This cross-tabulation could not run">
          {item.message}
        </Notice>
      </section>
    );
  }
  const cell = (r: number, c: number) => {
    const count = item.counts[r][c];
    if (view === "counts") return count.toLocaleString();
    const total = view === "row" ? item.rowTotals[r] : item.columnTotals[c];
    return total ? `${fmt((count / total) * 100, 1)}%` : "—";
  };
  return (
    <section className="panel comparison">
      <CardHead title={title} sub={item.methodLabel ?? undefined}>
        {remove}
      </CardHead>
      <p className="verdict">
        <span
          className={`status ${item.decision === "reject" ? "review" : "good"}`}
        >
          {item.decision === "reject"
            ? `Associated at α = ${item.alpha}`
            : `No evidence of association at α = ${item.alpha}`}
        </span>
        <span>{crosstabSentence(item)}</span>
      </p>
      <div className="xt-controls">
        <div className="seg" role="group" aria-label="Cell values">
          {(
            [
              ["counts", "Counts"],
              ["row", "Row %"],
              ["column", "Column %"],
            ] as [View, string][]
          ).map(([value, label]) => (
            <button
              key={value}
              className={view === value ? "active" : ""}
              aria-pressed={view === value}
              onClick={() => setView(value)}
            >
              {label}
            </button>
          ))}
        </div>
        <p className="xt-legend">
          <span>
            <i className="swatch r-neg-2" aria-hidden="true" /> more than
            expected
          </span>
          <span>
            <i className="swatch r-pos-2" aria-hidden="true" /> fewer than
            expected
          </span>
          <span>shading at |z| ≥ 1.96, 2.58, 3.29</span>
        </p>
      </div>
      <div className="table-scroll">
        <table className="num-table xt-table">
          <thead>
            <tr>
              <th scope="col">
                {item.row} \ {item.column}
              </th>
              {item.columnLevels.map((label) => (
                <th scope="col" key={label}>
                  {label}
                </th>
              ))}
              <th scope="col">Total</th>
            </tr>
          </thead>
          <tbody>
            {item.rowLevels.map((label, r) => (
              <tr key={label}>
                <th scope="row">
                  <b className="col-name">{label}</b>
                </th>
                {item.columnLevels.map((column, c) => (
                  <td
                    key={column}
                    className={residualClass(item.residuals[r][c])}
                    title={`n = ${item.counts[r][c]} · expected ${fmt(item.expected[r][c], 1)} · adjusted residual ${fmt(item.residuals[r][c], 2)}`}
                  >
                    {cell(r, c)}
                  </td>
                ))}
                <td>
                  <b>{item.rowTotals[r].toLocaleString()}</b>
                </td>
              </tr>
            ))}
            <tr className="xt-total">
              <th scope="row">Total</th>
              {item.columnTotals.map((total, c) => (
                <td key={c}>{total.toLocaleString()}</td>
              ))}
              <td>{item.n?.toLocaleString()}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p className="reason-line">{item.selectionReason}</p>
      {item.warnings.map((warning) => (
        <Notice key={warning} tone="warning">
          {warning}
        </Notice>
      ))}
    </section>
  );
}

export function Crosstab({
  analysis,
  onRerun,
}: {
  analysis: AnalysisResult;
  onRerun: (config: AnalysisConfig) => void;
}) {
  const config = analysis.config;
  const categorical = analysis.profile.columnsProfile.filter(
    (c) =>
      !config.excludedColumns.includes(c.name) &&
      (c.type === "Categorical" || c.type === "Boolean"),
  );
  const [draft, setDraft] = useState<CrosstabSpec>({
    row: categorical[0]?.name ?? "",
    column: categorical[1]?.name ?? categorical[0]?.name ?? "",
  });
  const specs = config.crosstabs ?? [];
  const results = analysis.crosstabs ?? [];
  const run = (crosstabs: CrosstabSpec[]) => onRerun({ ...config, crosstabs });
  return (
    <>
      <PageTitle
        title="Cross-tabulation"
        desc="Are two categorical variables associated? Shaded cells show where counts depart from independence."
      />
      <DemoLock>
        <section className="panel">
          <CardHead
            title="Add a cross-tabulation"
            sub="Both variables must be categorical or boolean (up to 20 levels each)."
          />
          {categorical.length >= 2 ? (
            <div className="builder-row xt-builder">
              <label>
                Rows
                <select
                  value={draft.row}
                  onChange={(e) => setDraft({ ...draft, row: e.target.value })}
                >
                  {categorical.map((c) => (
                    <option key={c.name}>{c.name}</option>
                  ))}
                </select>
              </label>
              <label>
                Columns
                <select
                  value={draft.column}
                  onChange={(e) =>
                    setDraft({ ...draft, column: e.target.value })
                  }
                >
                  {categorical.map((c) => (
                    <option key={c.name}>{c.name}</option>
                  ))}
                </select>
              </label>
              <button
                className="btn primary"
                disabled={specs.length >= 10 || draft.row === draft.column}
                onClick={() => run([...specs, draft])}
              >
                <Plus size={15} aria-hidden="true" /> Add and run
              </button>
            </div>
          ) : (
            <Notice title="Two categorical columns are needed">
              Include at least two categorical or boolean columns in Schema
              review.
            </Notice>
          )}
          {analysis.multipleTesting &&
            analysis.multipleTesting.tests > 1 &&
            analysis.multipleTesting.method !== "none" && (
              <p className="builder-key">
                p-values adjusted across {analysis.multipleTesting.tests} tests,
                including group comparisons (
                {analysis.multipleTesting.method === "holm"
                  ? "Holm"
                  : "Benjamini–Hochberg"}
                )
              </p>
            )}
        </section>
      </DemoLock>
      {results.length === 0 && (
        <p className="empty-compact">
          No cross-tabulations yet. Choose a row and a column variable above.
        </p>
      )}
      {results.map((item, index) => (
        <CrosstabCard
          key={`${item.row}-${item.column}-${index}`}
          item={item}
          onRemove={() => run(specs.filter((_, i) => i !== index))}
        />
      ))}
    </>
  );
}
