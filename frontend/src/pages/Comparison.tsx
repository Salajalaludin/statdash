import { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import type {
  AnalysisConfig,
  AnalysisResult,
  ComparisonResult,
  ComparisonSpec,
} from "../types";
import {
  CardHead,
  Notice,
  PageTitle,
  TypeMark,
  fmt,
  fmtInterval,
  fmtLevel,
  fmtP,
} from "../components/ui";
import { DemoLock } from "../components/DemoLock";
import { DEMO } from "../lib/demo";

const methodChoices: [ComparisonSpec["method"], string][] = [
  ["auto", "Automatic"],
  ["parametric", "Parametric (Welch)"],
  ["nonparametric", "Nonparametric (rank-based)"],
];

/** The same quotable sentence the reports print. */
export function comparisonSentence(item: ComparisonResult) {
  const df = item.df?.length
    ? `(${item.df.map((d) => fmt(d, 2)).join(", ")})`
    : "";
  let text = `${item.methodLabel}: ${item.statisticLabel}${df} = ${fmt(item.statistic, 3)}, p ${fmtP(item.pValue, true)}`;
  if (item.pAdjusted != null)
    text += ` (adjusted p ${fmtP(item.pAdjusted, true)})`;
  if (item.effect) {
    text += `; ${item.effect.name} = ${fmt(item.effect.value, 2)}`;
    if (item.effect.lower != null && item.effect.upper != null)
      text += ` [${fmt(item.effect.lower, 2)}, ${fmt(item.effect.upper, 2)}]`;
    if (item.effect.magnitude) text += ` (${item.effect.magnitude})`;
  }
  return `${text}; n = ${item.n?.toLocaleString()}.`;
}

function MeansPlot({ item }: { item: ComparisonResult }) {
  const lows = item.groups.map((g) => g.meanLower ?? g.mean);
  const highs = item.groups.map((g) => g.meanUpper ?? g.mean);
  const min = Math.min(...lows);
  const max = Math.max(...highs);
  const span = max - min || 1;
  const at = (value: number) => `${((value - min) / span) * 100}%`;
  return (
    <figure
      className="means-plot"
      role="img"
      aria-label={`Group means of ${item.outcome} with ${fmtLevel(item.level)} confidence intervals`}
    >
      {item.groups.map((g) => (
        <div className="means-row" key={g.label}>
          <span className="means-label" title={g.label}>
            {g.label}
          </span>
          <span className="means-track">
            {g.meanLower != null && g.meanUpper != null && (
              <i
                className="means-ci"
                style={{
                  left: at(g.meanLower),
                  width: `calc(${at(g.meanUpper)} - ${at(g.meanLower)})`,
                }}
              />
            )}
            <b className="means-dot" style={{ left: at(g.mean) }} />
          </span>
          <span className="means-value">{fmt(g.mean)}</span>
        </div>
      ))}
      <p className="means-axis" aria-hidden="true">
        <span>{fmt(min)}</span>
        <span>
          Mean of {item.outcome} with {fmtLevel(item.level)} CI
        </span>
        <span>{fmt(max)}</span>
      </p>
    </figure>
  );
}

function ComparisonCard({
  item,
  onRemove,
}: {
  item: ComparisonResult;
  onRemove: () => void;
}) {
  const title = `${item.outcome} by ${item.group}`;
  const remove = !DEMO && (
    <button
      className="btn"
      onClick={onRemove}
      aria-label={`Remove comparison ${title}`}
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
        <Notice tone="warning" title="This comparison could not run">
          {item.message}
        </Notice>
      </section>
    );
  }
  const level = fmtLevel(item.level);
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
            ? `Groups differ at α = ${item.alpha}`
            : `No evidence of a difference at α = ${item.alpha}`}
        </span>
        <span>{comparisonSentence(item)}</span>
      </p>
      <div className="comparison-grid">
        <MeansPlot item={item} />
        <dl className="comparison-facts">
          {item.difference && (
            <div>
              <dt>{item.difference.label}</dt>
              <dd>
                {fmt(item.difference.estimate)}
                {item.difference.lower != null && (
                  <small>
                    {" "}
                    {level} CI{" "}
                    {fmtInterval(item.difference.lower, item.difference.upper)}
                  </small>
                )}
              </dd>
            </div>
          )}
          {item.variance && (
            <div>
              <dt>Equal variances ({item.variance.test})</dt>
              <dd>
                p {fmtP(item.variance.pValue, true)}
                <small>
                  {item.variance.pValue < (item.alpha ?? 0.05)
                    ? " variances differ"
                    : " no evidence they differ"}
                </small>
              </dd>
            </div>
          )}
          <div>
            <dt>How the test was chosen</dt>
            <dd className="reason">{item.selectionReason}</dd>
          </div>
        </dl>
      </div>
      <div className="table-scroll">
        <table className="num-table">
          <thead>
            <tr>
              <th scope="col">Group</th>
              <th scope="col">n</th>
              <th scope="col">Mean</th>
              <th scope="col">Mean {level} CI</th>
              <th scope="col">SD</th>
              <th scope="col">Median</th>
              <th scope="col">Q1–Q3</th>
              <th scope="col">Shapiro–Wilk p</th>
            </tr>
          </thead>
          <tbody>
            {item.groups.map((g) => (
              <tr key={g.label}>
                <th scope="row">
                  <b className="col-name">{g.label}</b>
                </th>
                <td>{g.n.toLocaleString()}</td>
                <td>{fmt(g.mean)}</td>
                <td>{fmtInterval(g.meanLower, g.meanUpper)}</td>
                <td>{fmt(g.sd)}</td>
                <td>{fmt(g.median)}</td>
                <td>
                  {fmt(g.q1)}–{fmt(g.q3)}
                </td>
                <td>
                  {g.shapiroP != null
                    ? fmtP(g.shapiroP)
                    : g.n > 5000
                      ? "not run (n > 5,000)"
                      : "—"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {item.posthoc.length > 0 && (
        <>
          <h3 className="sub-head">Pairwise comparisons (Holm-adjusted)</h3>
          <div className="table-scroll">
            <table className="num-table">
              <thead>
                <tr>
                  <th scope="col">Pair</th>
                  <th scope="col">{item.posthoc[0].statisticLabel}</th>
                  <th scope="col">p</th>
                  <th scope="col">Holm p</th>
                  <th scope="col">Estimate</th>
                </tr>
              </thead>
              <tbody>
                {item.posthoc.map((pair) => (
                  <tr key={`${pair.a}-${pair.b}`}>
                    <th scope="row">
                      <b className="col-name">
                        {pair.a} vs {pair.b}
                      </b>
                    </th>
                    <td>{fmt(pair.statistic, 3)}</td>
                    <td>{fmtP(pair.pValue)}</td>
                    <td>{fmtP(pair.pAdjusted)}</td>
                    <td>{fmt(pair.estimate)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
      {item.warnings.map((warning) => (
        <Notice key={warning} tone="warning">
          {warning}
        </Notice>
      ))}
    </section>
  );
}

export function Comparison({
  analysis,
  onRerun,
}: {
  analysis: AnalysisResult;
  onRerun: (config: AnalysisConfig) => void;
}) {
  const config = analysis.config;
  const excluded = config.excludedColumns;
  const columns = analysis.profile.columnsProfile.filter(
    (c) => !excluded.includes(c.name),
  );
  const outcomes = columns.filter((c) => c.type.startsWith("Numeric"));
  const groups = columns.filter(
    (c) => c.type === "Categorical" || c.type === "Boolean",
  );
  const [draft, setDraft] = useState<ComparisonSpec>({
    outcome: outcomes[0]?.name ?? "",
    group: groups[0]?.name ?? "",
    method: "auto",
  });
  const specs = config.comparisons ?? [];
  const results = analysis.comparisons ?? [];
  const run = (comparisons: ComparisonSpec[], pAdjust = config.pAdjust) =>
    onRerun({ ...config, comparisons, pAdjust });
  const testing = analysis.multipleTesting;
  return (
    <>
      <PageTitle
        title="Group comparison"
        desc="Does a numeric outcome differ between groups? Each result states its test, effect size, and n."
      />
      <DemoLock>
        <section className="panel">
          <CardHead
            title="Add a comparison"
            sub="Outcome must be numeric; groups come from a categorical or boolean column."
          />
          {outcomes.length && groups.length ? (
            <div className="builder-row">
              <label>
                Outcome
                <select
                  value={draft.outcome}
                  onChange={(e) =>
                    setDraft({ ...draft, outcome: e.target.value })
                  }
                >
                  {outcomes.map((c) => (
                    <option key={c.name}>{c.name}</option>
                  ))}
                </select>
              </label>
              <label>
                Compared across
                <select
                  value={draft.group}
                  onChange={(e) =>
                    setDraft({ ...draft, group: e.target.value })
                  }
                >
                  {groups.map((c) => (
                    <option key={c.name}>{c.name}</option>
                  ))}
                </select>
              </label>
              <label>
                Test
                <select
                  value={draft.method}
                  onChange={(e) =>
                    setDraft({
                      ...draft,
                      method: e.target.value as ComparisonSpec["method"],
                    })
                  }
                >
                  {methodChoices.map(([value, label]) => (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Adjust p-values
                <select
                  value={config.pAdjust ?? "holm"}
                  onChange={(e) =>
                    run(specs, e.target.value as AnalysisConfig["pAdjust"])
                  }
                >
                  <option value="holm">Holm</option>
                  <option value="bh">Benjamini–Hochberg</option>
                  <option value="none">None</option>
                </select>
              </label>
              <button
                className="btn primary"
                disabled={specs.length >= 10}
                onClick={() => run([...specs, draft])}
              >
                <Plus size={15} aria-hidden="true" /> Add and run
              </button>
            </div>
          ) : (
            <Notice title="No comparison is possible yet">
              Include at least one numeric column and one categorical or boolean
              column in Schema review.
            </Notice>
          )}
          <p className="builder-key">
            <TypeMark group="numeric" /> outcome
            <TypeMark group="categorical" /> groups
            {testing && testing.tests > 1 && testing.method !== "none" && (
              <span>
                {" "}
                · p-values adjusted across {testing.tests} tests (
                {testing.method === "holm" ? "Holm" : "Benjamini–Hochberg"})
              </span>
            )}
          </p>
        </section>
      </DemoLock>
      {results.length === 0 && (
        <p className="empty-compact">
          No comparisons yet. Choose an outcome and a grouping column above.
        </p>
      )}
      {results.map((item, index) => (
        <ComparisonCard
          key={`${item.outcome}-${item.group}-${index}`}
          item={item}
          onRemove={() => run(specs.filter((_, i) => i !== index))}
        />
      ))}
    </>
  );
}
