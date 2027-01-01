import { useState } from "react";
import type { AnalysisResult } from "../types";
import { CardHead, Notice, PageTitle, fmt, fmtP } from "../components/ui";

export function Normality({ analysis }: { analysis: AnalysisResult }) {
  const [selected, setSelected] = useState(analysis.normality[0]?.column ?? "");
  const result = analysis.normality.find((r) => r.column === selected);
  return (
    <>
      <PageTitle
        title="Normality"
        desc="Shapiro–Wilk paired with reproducible sampling and Q–Q diagnostics."
      >
        <select
          aria-label="Normality variable"
          value={selected}
          onChange={(e) => setSelected(e.target.value)}
        >
          {analysis.normality.map((r) => (
            <option key={r.column}>{r.column}</option>
          ))}
        </select>
      </PageTitle>
      <Notice tone="warning" title="Read the test together with the Q–Q plot">
        Large samples detect trivial deviations, and failing to reject does not
        prove normality.
      </Notice>
      {result ? (
        <div className="analysis-grid">
          <section className="panel result-card">
            <div className="result-top">
              <div>
                <h2>{result.column}</h2>
                <p>
                  {result.eligible
                    ? "Shapiro–Wilk test of normality"
                    : "Not eligible for Shapiro–Wilk"}
                </p>
              </div>
              <span
                className={`status ${!result.eligible ? "muted" : result.decision === "reject" ? "review" : "good"}`}
              >
                {!result.eligible
                  ? "Not tested"
                  : result.decision === "reject"
                    ? "Reject H₀"
                    : "Insufficient evidence to reject H₀"}
              </span>
            </div>
            <div className="result-values">
              <p>
                <span>Valid n</span>
                <b>{result.valid_n.toLocaleString()}</b>
                <small>
                  {result.sampled
                    ? `sampled to ${result.tested_n}`
                    : "all tested"}
                </small>
              </p>
              <p>
                <span>Statistic W</span>
                <b>{fmt(result.statistic, 4)}</b>
                <small>Test statistic</small>
              </p>
              <p>
                <span>p-value</span>
                <b>{fmtP(result.p_value)}</b>
                <small>α = {result.alpha}</small>
              </p>
            </div>
            <p className="interpretation">
              {result.interpretation ?? result.warning}
            </p>
          </section>
          <section className="panel qq-card">
            <CardHead
              title="Q–Q plot"
              sub={`Observed vs. theoretical quantiles · ${(result.qq ?? []).length.toLocaleString()} points`}
            />
            <QQ points={result.qq ?? []} />
          </section>
        </div>
      ) : (
        <Notice title="No numeric variables in this analysis">
          Shapiro–Wilk runs on numeric columns. Include one in Schema review or
          Analysis settings.
        </Notice>
      )}
    </>
  );
}
function QQ({
  points,
}: {
  points: { theoretical: number; observed: number }[];
}) {
  if (!points.length) return <div className="empty-compact">No Q–Q data</div>;
  const xs = points.map((p) => p.theoretical),
    ys = points.map((p) => p.observed),
    minX = Math.min(...xs),
    maxX = Math.max(...xs),
    minY = Math.min(...ys),
    maxY = Math.max(...ys);
  return (
    <div className="scatter-frame qq-frame">
      <div
        className="qq"
        role="img"
        aria-label={`Q–Q plot with ${points.length} points; theoretical ${fmt(minX)} to ${fmt(maxX)}, observed ${fmt(minY)} to ${fmt(maxY)}`}
      >
        <div className="qq-inner">
          <svg
            className="qq-ref"
            viewBox="0 0 100 100"
            preserveAspectRatio="none"
            aria-hidden="true"
          >
            <line x1="0" y1="100" x2="100" y2="0" />
          </svg>
          {points.map((p, i) => (
            <i
              key={i}
              className="dot"
              style={{
                left: `${((p.theoretical - minX) / Math.max(0.0001, maxX - minX)) * 100}%`,
                bottom: `${((p.observed - minY) / Math.max(0.0001, maxY - minY)) * 100}%`,
              }}
            />
          ))}
        </div>
      </div>
      <p className="axis-x qq-axis" aria-hidden="true">
        <span>{fmt(minX)}</span>
        <b>Theoretical quantile</b>
        <span>{fmt(maxX)}</span>
      </p>
      <p className="axis-y qq-axis" aria-hidden="true">
        <span>{fmt(maxY)}</span>
        <b>Observed</b>
        <span>{fmt(minY)}</span>
      </p>
    </div>
  );
}
