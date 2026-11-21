import { useState } from "react";
import { ChevronLeft, ChevronRight, Download } from "lucide-react";
import type { AnalysisResult } from "../types";
import { BarList, Histogram, downloadHistogram } from "../components/charts";
import {
  CardHead,
  Notice,
  PageTitle,
  fmt,
  fmtInterval,
  fmtLevel,
} from "../components/ui";

export function Distribution({ analysis }: { analysis: AnalysisResult }) {
  const options = [
    ...analysis.distributions.map((item) => ({
      column: item.column,
      kind: "numeric",
    })),
    ...analysis.categoricalDistributions.map((item) => ({
      column: item.column,
      kind: "categorical",
    })),
    ...analysis.datetimeDistributions.map((item) => ({
      column: item.column,
      kind: "datetime",
    })),
  ];
  const [selected, setSelected] = useState(options[0]?.column ?? "");
  const distribution = analysis.distributions.find(
    (item) => item.column === selected,
  );
  const category = analysis.categoricalDistributions.find(
    (item) => item.column === selected,
  );
  const temporal = analysis.datetimeDistributions.find(
    (item) => item.column === selected,
  );
  const summary = analysis.profile.columnsProfile.find(
    (item) => item.name === selected,
  );
  const interval = analysis.intervals?.find((item) => item.column === selected);
  const index = options.findIndex((item) => item.column === selected);
  const step = (delta: number) =>
    options.length &&
    setSelected(
      options[(index + delta + options.length) % options.length].column,
    );
  return (
    <>
      <PageTitle
        title="Distributions"
        desc="Type-aware numeric, categorical, and datetime distributions."
      >
        <div className="stepper">
          <button
            className="btn icon"
            aria-label="Previous variable"
            onClick={() => step(-1)}
            disabled={options.length < 2}
          >
            <ChevronLeft size={16} />
          </button>
          <select
            aria-label="Selected variable"
            value={selected}
            onChange={(e) => setSelected(e.target.value)}
          >
            {options.map((item) => (
              <option key={`${item.kind}-${item.column}`} value={item.column}>
                {item.column} · {item.kind}
              </option>
            ))}
          </select>
          <button
            className="btn icon"
            aria-label="Next variable"
            onClick={() => step(1)}
            disabled={options.length < 2}
          >
            <ChevronRight size={16} />
          </button>
          <span className="stepper-count">
            {index + 1} of {options.length}
          </span>
        </div>
      </PageTitle>
      {distribution && (
        <div className="dist-stack">
          <section className="panel big-chart">
            <CardHead
              title={`${selected} distribution`}
              sub={`n = ${distribution.valid_n.toLocaleString()} valid observations · ${distribution.histogram.length} bins`}
            >
              <button
                className="btn"
                onClick={() => downloadHistogram(distribution)}
              >
                <Download size={14} aria-hidden="true" /> Download SVG
              </button>
            </CardHead>
            <Histogram distribution={distribution} />
            <div className="table-scroll chart-data">
              <table>
                <caption>Accessible histogram data</caption>
                <thead>
                  <tr>
                    <th>Bin start</th>
                    <th>Bin end</th>
                    <th>Count</th>
                  </tr>
                </thead>
                <tbody>
                  {distribution.histogram.map((bin, index) => (
                    <tr key={index}>
                      <td>{fmt(bin.start)}</td>
                      <td>{fmt(bin.end)}</td>
                      <td>{bin.count.toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
          <section className="panel summary-panel">
            <CardHead
              title="Distribution summary"
              sub="Available-case analysis"
            />
            <dl>
              {[
                ["Valid n", summary?.valid],
                ["Mean", summary?.mean],
                [`Mean ${fmtLevel(interval?.level)} CI`, interval],
                ["Median", summary?.median],
                ["Std. dev.", summary?.std],
                ["Skewness", summary?.skewness],
                ["IQR", summary?.iqr],
                ["IQR outliers", summary?.outliers],
              ].map(([label, value]) => (
                <div key={String(label)}>
                  <dt>{String(label)}</dt>
                  <dd>
                    {typeof value === "number"
                      ? fmt(value)
                      : value && typeof value === "object"
                        ? fmtInterval(value.meanLower, value.meanUpper)
                        : "—"}
                  </dd>
                </div>
              ))}
            </dl>
            <Notice tone="warning">
              The IQR rule is exploratory. An outlier is not proof that a value
              is wrong.
            </Notice>
          </section>
        </div>
      )}
      {category && (
        <section className="panel">
          <CardHead
            title={`${selected} categories`}
            sub={`Top ${category.values.length} categories · counts and percentages`}
          />
          <BarList
            group="categorical"
            items={category.values.map((item) => ({
              label: item.label,
              count: item.value,
            }))}
          />
          <div className="table-scroll chart-data">
            <table>
              <caption>Category frequency data</caption>
              <thead>
                <tr>
                  <th>Category</th>
                  <th>Count</th>
                  <th>Percentage</th>
                  <th>{fmtLevel(category.level)} CI (Wilson)</th>
                </tr>
              </thead>
              <tbody>
                {category.values.map((item) => (
                  <tr key={item.label}>
                    <td>{item.label}</td>
                    <td>{item.value.toLocaleString()}</td>
                    <td>{fmt(item.percentage)}%</td>
                    <td>
                      {item.ciLower == null || item.ciUpper == null
                        ? "—"
                        : `${fmt(item.ciLower)}% to ${fmt(item.ciUpper)}%`}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
      {temporal && (
        <section className="panel">
          <CardHead
            title={`${selected} over time`}
            sub="Automatically selected calendar buckets"
          />
          <BarList group="datetime" items={temporal.buckets} />
          <div className="table-scroll chart-data">
            <table>
              <caption>Datetime frequency data</caption>
              <thead>
                <tr>
                  <th>Period</th>
                  <th>Count</th>
                </tr>
              </thead>
              <tbody>
                {temporal.buckets.map((item) => (
                  <tr key={item.label}>
                    <td>{item.label}</td>
                    <td>{item.count.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
      {!options.length && (
        <Notice title="No eligible distributions">
          Every column is excluded or of a type that has no distribution view.
        </Notice>
      )}
    </>
  );
}
