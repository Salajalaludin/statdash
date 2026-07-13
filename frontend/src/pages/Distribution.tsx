import { useState } from "react";
import { AlertTriangle, Download, Info } from "lucide-react";
import type { AnalysisResult } from "../types";
import { BarList, Histogram, downloadHistogram } from "../components/charts";
import { CardHead, PageTitle, fmt } from "../components/ui";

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
  return (
    <>
      <PageTitle
        title="Distributions"
        desc="Type-aware numeric, categorical, and datetime distributions."
      >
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
      </PageTitle>
      {distribution && (
        <div className="analysis-grid">
          <section className="card big-chart">
            <CardHead
              title={`${selected} distribution`}
              sub={`${distribution.valid_n.toLocaleString()} valid observations`}
            >
              <button
                className="outline-btn"
                onClick={() => downloadHistogram(distribution)}
              >
                <Download size={14} /> SVG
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
          <section className="card summary-panel">
            <CardHead
              title="Distribution summary"
              sub="Available-case analysis"
            />
            <dl>
              {[
                ["Valid n", summary?.valid],
                ["Mean", summary?.mean],
                ["Median", summary?.median],
                ["Std. dev.", summary?.std],
                ["Skewness", summary?.skewness],
                ["IQR", summary?.iqr],
                ["IQR outliers", summary?.outliers],
              ].map(([label, value]) => (
                <div key={String(label)}>
                  <dt>{label}</dt>
                  <dd>{typeof value === "number" ? fmt(value) : "—"}</dd>
                </div>
              ))}
            </dl>
            <div className="note">
              <AlertTriangle />
              <span>
                The IQR rule is exploratory and does not prove invalidity.
              </span>
            </div>
          </section>
        </div>
      )}
      {category && (
        <section className="card distribution-card">
          <CardHead
            title={`${selected} categories`}
            sub={`Top ${category.values.length} categories · counts and percentages`}
          />
          <BarList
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
                </tr>
              </thead>
              <tbody>
                {category.values.map((item) => (
                  <tr key={item.label}>
                    <td>{item.label}</td>
                    <td>{item.value.toLocaleString()}</td>
                    <td>{fmt(item.percentage)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
      {temporal && (
        <section className="card distribution-card">
          <CardHead
            title={`${selected} over time`}
            sub="Automatically selected calendar buckets"
          />
          <BarList items={temporal.buckets} />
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
        <div className="notice">
          <Info />
          No eligible distributions.
        </div>
      )}
    </>
  );
}
