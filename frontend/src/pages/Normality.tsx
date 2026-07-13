import { useState } from "react";
import { AlertTriangle, FlaskConical, Info } from "lucide-react";
import type { AnalysisConfig, AnalysisResult } from "../types";
import { CardHead, PageTitle, fmt } from "../components/ui";

export function Normality({
  analysis,
  onRerun,
}: {
  analysis: AnalysisResult;
  onRerun: (config: AnalysisConfig) => void;
}) {
  const [selected, setSelected] = useState(analysis.normality[0]?.column ?? "");
  const result = analysis.normality.find((r) => r.column === selected);
  return (
    <>
      <PageTitle
        title="Normality"
        desc="Shapiro–Wilk paired with reproducible sampling and Q–Q diagnostics."
      >
        <div className="page-controls">
          <select
            aria-label="Normality variable"
            value={selected}
            onChange={(e) => setSelected(e.target.value)}
          >
            {analysis.normality.map((r) => (
              <option key={r.column}>{r.column}</option>
            ))}
          </select>
          <button
            className="primary-small"
            onClick={() => onRerun(analysis.config)}
          >
            <FlaskConical /> Run analysis
          </button>
        </div>
      </PageTitle>
      <div className="notice amber">
        <AlertTriangle />
        <p>
          <b>Interpret tests with visual diagnostics</b>
          <span>
            Large samples can detect trivial deviations; failure to reject does
            not prove normality.
          </span>
        </p>
      </div>
      {result ? (
        <div className="analysis-grid">
          <section className="card result-card">
            <div className="result-top">
              <div>
                <span>{result.eligible ? "SHAPIRO–WILK" : "NOT ELIGIBLE"}</span>
                <h2>{result.column}</h2>
              </div>
              <span
                className={`status ${result.decision === "reject" ? "review" : "good"}`}
              >
                {result.decision === "reject"
                  ? "Reject H₀"
                  : "Insufficient evidence"}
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
                <b>{fmt(result.p_value, 5)}</b>
                <small>α = {result.alpha}</small>
              </p>
            </div>
            <p className="interpretation">
              {result.interpretation ?? result.warning}
            </p>
          </section>
          <section className="card qq-card">
            <CardHead
              title="Q–Q plot"
              sub="Observed vs. theoretical quantiles"
            />
            <QQ points={result.qq ?? []} />
          </section>
        </div>
      ) : (
        <div className="notice">
          <Info />
          No eligible numeric variables.
        </div>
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
    <div
      className="qq"
      role="img"
      aria-label={`Q–Q plot with ${points.length} points`}
    >
      <i className="qq-line" />
      {points.map((p, i) => (
        <i
          key={i}
          className="dot"
          style={{
            left: `${5 + ((p.theoretical - minX) / Math.max(0.0001, maxX - minX)) * 90}%`,
            bottom: `${5 + ((p.observed - minY) / Math.max(0.0001, maxY - minY)) * 90}%`,
          }}
        />
      ))}
    </div>
  );
}
