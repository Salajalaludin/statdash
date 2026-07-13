import { ArrowUp, Info } from "lucide-react";
import type { AnalysisConfig, AnalysisResult } from "../types";
import { CardHead, PageTitle, fmt } from "../components/ui";

export function Correlation({
  analysis,
  onRerun,
}: {
  analysis: AnalysisResult;
  onRerun: (config: AnalysisConfig) => void;
}) {
  const c = analysis.correlation;
  const scatter = analysis.scatter;
  const change = (method: "pearson" | "spearman") =>
    onRerun({ ...analysis.config, correlationMethod: method });
  const xs = scatter?.points.map((point) => point.x) ?? [],
    ys = scatter?.points.map((point) => point.y) ?? [],
    minX = Math.min(...xs),
    maxX = Math.max(...xs),
    minY = Math.min(...ys),
    maxY = Math.max(...ys);
  return (
    <>
      <PageTitle
        title="Correlation"
        desc="Pairwise associations with coefficients, p-values, sample sizes, and scatter diagnostics."
      >
        <div className="seg">
          <button
            className={c.method === "pearson" ? "active" : ""}
            onClick={() => change("pearson")}
          >
            Pearson
          </button>
          <button
            className={c.method === "spearman" ? "active" : ""}
            onClick={() => change("spearman")}
          >
            Spearman
          </button>
        </div>
      </PageTitle>
      <div className="notice">
        <Info />
        <p>
          <b>
            {c.missing_strategy === "listwise"
              ? "Listwise"
              : "Pairwise available"}{" "}
            observations
          </b>
          <span>{c.warning}</span>
        </p>
      </div>
      {c.columns.length ? (
        <>
          <div className="analysis-grid">
            <section className="card heat-card">
              <CardHead
                title="Correlation matrix"
                sub={`${c.method} coefficient · exact n per cell`}
              />
              <div
                className="heatmap"
                style={{
                  gridTemplateColumns: `80px repeat(${c.columns.length},1fr)`,
                }}
              >
                <div />
                {c.columns.map((label) => (
                  <b key={label}>{label}</b>
                ))}
                {c.columns.flatMap((row, i) => [
                  <strong key={`r${i}`}>{row}</strong>,
                  ...c.coefficients[i].map((value, j) => (
                    <button
                      key={`${i}-${j}`}
                      title={`p=${fmt(c.p_values[i][j], 5)}`}
                      style={{
                        background: `rgba(${value != null && value < 0 ? "236,112,76" : "45,174,148"},${value == null ? 0.05 : 0.12 + Math.abs(value) * 0.78})`,
                      }}
                    >
                      {fmt(value)}
                      <small>n={c.sample_sizes[i][j].toLocaleString()}</small>
                    </button>
                  )),
                ])}
              </div>
            </section>
            <section className="card relationships">
              <CardHead
                title="Strongest relationships"
                sub="Sorted by absolute coefficient"
              />
              {c.relationships.slice(0, 6).map((item) => (
                <article key={`${item.left}-${item.right}`}>
                  <div>
                    <ArrowUp className={item.coefficient < 0 ? "down" : ""} />
                  </div>
                  <p>
                    <b>
                      {item.left} ↔ {item.right}
                    </b>
                    <span>
                      r = {fmt(item.coefficient, 3)} · p ={" "}
                      {fmt(item.p_value, 5)} · n = {item.n.toLocaleString()}
                    </span>
                  </p>
                </article>
              ))}
            </section>
          </div>
          {scatter && scatter.points.length > 0 && (
            <section className="card scatter-card">
              <CardHead
                title={`${scatter.left} vs ${scatter.right}`}
                sub={`${scatter.points.length.toLocaleString()} reproducibly sampled paired observations`}
              />
              <div
                className="scatter"
                role="img"
                aria-label={`Scatterplot of ${scatter.left} and ${scatter.right}`}
              >
                {scatter.points.map((point, index) => (
                  <i
                    key={index}
                    style={{
                      left: `${3 + ((point.x - minX) / Math.max(0.0001, maxX - minX)) * 94}%`,
                      bottom: `${3 + ((point.y - minY) / Math.max(0.0001, maxY - minY)) * 94}%`,
                    }}
                  />
                ))}
              </div>
              <div className="table-scroll chart-data">
                <table>
                  <caption>Accessible scatterplot data</caption>
                  <thead>
                    <tr>
                      <th>{scatter.left}</th>
                      <th>{scatter.right}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {scatter.points.slice(0, 100).map((point, index) => (
                      <tr key={index}>
                        <td>{fmt(point.x, 5)}</td>
                        <td>{fmt(point.y, 5)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          )}
        </>
      ) : (
        <div className="notice">
          <Info />
          At least two eligible numeric variables are required.
        </div>
      )}
    </>
  );
}
