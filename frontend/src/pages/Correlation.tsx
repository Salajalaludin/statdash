import { useState } from "react";
import type { AnalysisConfig, AnalysisResult } from "../types";
import { CardHead, Notice, PageTitle, fmt, fmtP } from "../components/ui";

/** One fixed ramp, used for every coefficient on every screen. */
const ramp = [0.2, 0.4, 0.6, 0.8, 1];
const step = (value: number) =>
  ramp.findIndex((edge) => Math.abs(value) <= edge) + 1;

export function Correlation({
  analysis,
  onRerun,
}: {
  analysis: AnalysisResult;
  onRerun: (config: AnalysisConfig) => void;
}) {
  const c = analysis.correlation;
  const scatter = analysis.scatter;
  const [focus, setFocus] = useState<[number, number] | null>(null);
  const change = (method: "pearson" | "spearman") =>
    onRerun({ ...analysis.config, correlationMethod: method });
  const symbol = c.method === "spearman" ? "ρ" : "r";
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
        desc="Pairwise association with the coefficient, p-value, and n for every pair."
      >
        <div className="seg" role="group" aria-label="Correlation method">
          <button
            className={c.method === "pearson" ? "active" : ""}
            aria-pressed={c.method === "pearson"}
            onClick={() => change("pearson")}
          >
            Pearson
          </button>
          <button
            className={c.method === "spearman" ? "active" : ""}
            aria-pressed={c.method === "spearman"}
            onClick={() => change("spearman")}
          >
            Spearman
          </button>
        </div>
      </PageTitle>
      <Notice
        title={`${c.missing_strategy === "listwise" ? "Listwise" : "Pairwise available"} observations`}
      >
        {c.warning}
      </Notice>
      {c.columns.length ? (
        <>
          <div className="analysis-grid">
            <section className="panel heat-card">
              <CardHead
                title="Correlation matrix"
                sub={`${c.method === "spearman" ? "Spearman ρ" : "Pearson r"} · n shown in each cell`}
              />
              <div className="table-scroll">
                <table
                  className="heatmap"
                  onMouseLeave={() => setFocus(null)}
                  onBlur={() => setFocus(null)}
                >
                  <thead>
                    <tr>
                      <th />
                      {c.columns.map((label, j) => (
                        <th
                          key={label}
                          scope="col"
                          className={focus?.[1] === j ? "focus" : undefined}
                        >
                          {label}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {c.columns.map((row, i) => (
                      <tr key={row}>
                        <th
                          scope="row"
                          className={focus?.[0] === i ? "focus" : undefined}
                        >
                          {row}
                        </th>
                        {c.coefficients[i].map((value, j) => {
                          const dimmed =
                            focus && focus[0] !== i && focus[1] !== j;
                          return (
                            <td
                              key={j}
                              tabIndex={0}
                              onMouseEnter={() => setFocus([i, j])}
                              onFocus={() => setFocus([i, j])}
                              title={`${row} × ${c.columns[j]}: ${symbol} = ${fmt(value, 3)}, p ${fmtP(c.p_values[i][j], true)}, n = ${c.sample_sizes[i][j].toLocaleString()}`}
                              className={[
                                value == null
                                  ? "r-none"
                                  : `r-${value < 0 ? "neg" : "pos"}-${step(value)}`,
                                dimmed ? "dim" : "",
                              ].join(" ")}
                            >
                              <b>{fmt(value)}</b>
                              <small>
                                n={c.sample_sizes[i][j].toLocaleString()}
                              </small>
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="ramp" aria-label="Colour ramp for |coefficient|">
                <span>−1</span>
                {[...ramp].reverse().map((edge, k) => (
                  <i key={`n${edge}`} className={`r-neg-${5 - k}`} />
                ))}
                {ramp.map((edge, k) => (
                  <i key={`p${edge}`} className={`r-pos-${k + 1}`} />
                ))}
                <span>+1</span>
                <small>Steps of 0.2 in |{symbol}|</small>
              </div>
            </section>
            <section className="panel relationships">
              <CardHead
                title="Strongest relationships"
                sub={`Sorted by |${symbol}|`}
              />
              <ol>
                {c.relationships.slice(0, 6).map((item) => (
                  <li key={`${item.left}-${item.right}`}>
                    <i
                      className={`swatch r-${item.coefficient < 0 ? "neg" : "pos"}-${step(item.coefficient)}`}
                      aria-hidden="true"
                    />
                    <p>
                      <b>
                        {item.left} × {item.right}
                      </b>
                      <span>
                        {symbol} = {fmt(item.coefficient, 3)} · p{" "}
                        {fmtP(item.p_value, true)} · n ={" "}
                        {item.n.toLocaleString()}
                      </span>
                    </p>
                  </li>
                ))}
              </ol>
            </section>
          </div>
          {scatter && scatter.points.length > 0 && (
            <section className="panel scatter-card">
              <CardHead
                title={`${scatter.left} vs ${scatter.right}`}
                sub={`${scatter.points.length.toLocaleString()} paired observations, sampled reproducibly`}
              />
              <div className="scatter-frame">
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
                <p className="axis-x" aria-hidden="true">
                  <span>{fmt(minX)}</span>
                  <b>{scatter.left}</b>
                  <span>{fmt(maxX)}</span>
                </p>
                <p className="axis-y" aria-hidden="true">
                  <span>{fmt(maxY)}</span>
                  <b>{scatter.right}</b>
                  <span>{fmt(minY)}</span>
                </p>
              </div>
              <div className="table-scroll chart-data">
                <table>
                  <caption>Scatterplot data (first 100 points)</caption>
                  <thead>
                    <tr>
                      <th scope="col">{scatter.left}</th>
                      <th scope="col">{scatter.right}</th>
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
        <Notice title="Two numeric variables needed">
          Correlation needs at least two eligible numeric columns.
        </Notice>
      )}
    </>
  );
}
