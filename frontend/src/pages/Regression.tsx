import { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import type {
  AnalysisConfig,
  AnalysisResult,
  RegressionResult,
  RegressionSpec,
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
  typeGroup,
} from "../components/ui";
import { DemoLock } from "../components/DemoLock";
import { DEMO } from "../lib/demo";

/** The same quotable sentence the reports print. */
export function regressionSentence(item: RegressionResult) {
  let text = `Linear regression of ${item.outcome}: R² = ${fmt(item.rSquared, 3)}, adjusted R² = ${fmt(item.adjRSquared, 3)}`;
  if (item.fStatistic != null && item.df)
    text += `, F(${fmt(item.df[0])}, ${fmt(item.df[1])}) = ${fmt(item.fStatistic, 3)}, p ${fmtP(item.pValue, true)}`;
  return `${text}; residual SE = ${fmt(item.residualSE)}; n = ${item.n?.toLocaleString()}.`;
}

function ResidualPlot({ item }: { item: RegressionResult }) {
  const points = item.residualPoints;
  if (!points.length) return null;
  const xs = points.map((p) => p.fitted);
  const ys = points.map((p) => p.residual);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const bound = Math.max(...ys.map(Math.abs)) || 1;
  const left = (x: number) =>
    `${3 + ((x - minX) / Math.max(1e-9, maxX - minX)) * 94}%`;
  const bottom = (y: number) => `${50 + (y / bound) * 46}%`;
  return (
    <div className="scatter-frame residual-frame">
      <div
        className="scatter residual-plot"
        role="img"
        aria-label={`Residuals against fitted values for ${points.length} observations`}
      >
        <span className="zero-line" aria-hidden="true" />
        {points.map((p, i) => (
          <i
            key={i}
            style={{ left: left(p.fitted), bottom: bottom(p.residual) }}
          />
        ))}
      </div>
      <p className="axis-x" aria-hidden="true">
        <span>{fmt(minX)}</span>
        <b>Fitted value</b>
        <span>{fmt(maxX)}</span>
      </p>
      <p className="axis-y" aria-hidden="true">
        <span>{fmt(bound)}</span>
        <b>Residual</b>
        <span>{fmt(-bound)}</span>
      </p>
    </div>
  );
}

function RegressionCard({
  item,
  onRemove,
}: {
  item: RegressionResult;
  onRemove: () => void;
}) {
  const title = `${item.outcome} ~ ${item.predictors.join(" + ")}`;
  const remove = !DEMO && (
    <button
      className="btn"
      onClick={onRemove}
      aria-label={`Remove model ${title}`}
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
        <Notice tone="warning" title="This model could not be fitted">
          {item.message}
        </Notice>
      </section>
    );
  }
  const level = fmtLevel(item.level);
  const references = Object.entries(item.references);
  return (
    <section className="panel comparison">
      <CardHead title={title} sub="Ordinary least squares">
        {remove}
      </CardHead>
      <p className="verdict">
        <span
          className={`status ${item.pValue != null && item.pValue < (item.alpha ?? 0.05) ? "review" : "good"}`}
        >
          {item.pValue != null && item.pValue < (item.alpha ?? 0.05)
            ? `Model explains variation at α = ${item.alpha}`
            : `No evidence the model explains variation at α = ${item.alpha}`}
        </span>
        <span>{regressionSentence(item)}</span>
      </p>
      <div className="table-scroll">
        <table className="num-table">
          <thead>
            <tr>
              <th scope="col">Term</th>
              <th scope="col">Estimate</th>
              <th scope="col">{level} CI</th>
              <th scope="col">SE</th>
              <th scope="col">t</th>
              <th scope="col">p</th>
              <th scope="col">Std. β</th>
              <th scope="col">VIF</th>
            </tr>
          </thead>
          <tbody>
            {item.terms.map((term) => (
              <tr key={term.term}>
                <th scope="row">
                  <b className="col-name">{term.term}</b>
                </th>
                <td>{fmt(term.estimate, 3)}</td>
                <td>{fmtInterval(term.lower, term.upper, 3)}</td>
                <td>{fmt(term.se, 3)}</td>
                <td>{fmt(term.t, 2)}</td>
                <td>{fmtP(term.pValue)}</td>
                <td>{fmt(term.standardized, 2)}</td>
                <td
                  className={
                    term.vif != null && term.vif > 5 ? "warn-text" : ""
                  }
                >
                  {fmt(term.vif, 2)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="reason-line">
        {references.length > 0 &&
          `Categorical terms compare each level with the reference: ${references
            .map(([name, ref]) => `${name} = ${ref}`)
            .join("; ")}. `}
        Coefficient p-values are not adjusted for multiple testing.
      </p>
      <div className="comparison-grid regression-grid">
        <div>
          <h3 className="sub-head">Residuals vs fitted</h3>
          <ResidualPlot item={item} />
        </div>
        <dl className="comparison-facts">
          <div>
            <dt>Residual normality (Shapiro–Wilk)</dt>
            <dd>
              p {fmtP(item.residualShapiroP, true)}
              <small>
                {item.residualShapiroP != null &&
                item.residualShapiroP < (item.alpha ?? 0.05)
                  ? " residuals depart from normal; CIs may be off"
                  : " no evidence of non-normal residuals"}
              </small>
            </dd>
          </div>
          <div>
            <dt>What to look for</dt>
            <dd className="reason">
              Points should scatter evenly around zero. A curve suggests a
              missing non-linear term; a funnel suggests unequal variance.
            </dd>
          </div>
        </dl>
      </div>
      {item.warnings.map((warning) => (
        <Notice key={warning} tone="warning">
          {warning}
        </Notice>
      ))}
    </section>
  );
}

export function Regression({
  analysis,
  onRerun,
}: {
  analysis: AnalysisResult;
  onRerun: (config: AnalysisConfig) => void;
}) {
  const config = analysis.config;
  const usable = analysis.profile.columnsProfile.filter(
    (c) => !config.excludedColumns.includes(c.name),
  );
  const outcomes = usable.filter((c) => c.type.startsWith("Numeric"));
  const candidates = usable.filter(
    (c) =>
      c.type.startsWith("Numeric") ||
      c.type === "Categorical" ||
      c.type === "Boolean",
  );
  const [outcome, setOutcome] = useState(outcomes[0]?.name ?? "");
  const [predictors, setPredictors] = useState<string[]>([]);
  const specs = config.regressions ?? [];
  const results = analysis.regressions ?? [];
  const run = (regressions: RegressionSpec[]) =>
    onRerun({ ...config, regressions });
  return (
    <>
      <PageTitle
        title="Regression"
        desc="Which variables predict a numeric outcome, holding the others constant?"
      />
      <DemoLock>
        <section className="panel">
          <CardHead
            title="Fit a linear model"
            sub="Numeric outcome; numeric, categorical, or boolean predictors. Rows with any missing value in the model are left out."
          />
          {outcomes.length && candidates.length > 1 ? (
            <div className="model-builder">
              <label>
                Outcome
                <select
                  value={outcome}
                  onChange={(e) => {
                    setOutcome(e.target.value);
                    setPredictors(
                      predictors.filter((p) => p !== e.target.value),
                    );
                  }}
                >
                  {outcomes.map((c) => (
                    <option key={c.name}>{c.name}</option>
                  ))}
                </select>
              </label>
              <fieldset className="filter-choices predictor-choices">
                <legend>Predictors</legend>
                {candidates
                  .filter((c) => c.name !== outcome)
                  .map((c) => (
                    <label key={c.name}>
                      <input
                        type="checkbox"
                        checked={predictors.includes(c.name)}
                        onChange={(e) =>
                          setPredictors(
                            e.target.checked
                              ? [...predictors, c.name]
                              : predictors.filter((p) => p !== c.name),
                          )
                        }
                      />
                      <TypeMark group={typeGroup(c.type)} />
                      {c.name}
                    </label>
                  ))}
              </fieldset>
              <button
                className="btn primary"
                disabled={!predictors.length || specs.length >= 5}
                onClick={() => run([...specs, { outcome, predictors }])}
              >
                <Plus size={15} aria-hidden="true" /> Fit model
              </button>
            </div>
          ) : (
            <Notice title="A model needs a numeric outcome and a predictor">
              Include at least one numeric column and one other usable column in
              Schema review.
            </Notice>
          )}
        </section>
      </DemoLock>
      {results.length === 0 && (
        <p className="empty-compact">
          No models yet. Choose an outcome and one or more predictors above.
        </p>
      )}
      {results.map((item, index) => (
        <RegressionCard
          key={`${item.outcome}-${index}`}
          item={item}
          onRemove={() => run(specs.filter((_, i) => i !== index))}
        />
      ))}
    </>
  );
}
