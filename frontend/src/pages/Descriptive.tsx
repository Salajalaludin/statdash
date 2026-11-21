import { Download } from "lucide-react";
import type { DatasetProfile, DescriptiveInterval } from "../types";
import { downloadFile } from "../components/charts";
import {
  CardHead,
  Notice,
  PageTitle,
  TypeMark,
  columnLetter,
  fmt,
  fmtInterval,
  fmtLevel,
  typeGroup,
} from "../components/ui";

export const safeCsvValue = (value: unknown) => {
  const text = String(value ?? "");
  return /^(?:[\t\r\n]|\s*[=+\-@])/.test(text) ? `'${text}` : text;
};

export function Descriptive({
  profile,
  excluded = [],
  intervals = [],
}: {
  profile: DatasetProfile;
  excluded?: string[];
  intervals?: DescriptiveInterval[];
}) {
  const intervalOf = (name: string) =>
    intervals.find((item) => item.column === name);
  const level = fmtLevel(intervals[0]?.level);
  const ref = (name: string) =>
    columnLetter(profile.columnsProfile.findIndex((c) => c.name === name));
  const numeric = profile.columnsProfile.filter((c) =>
    c.type.startsWith("Numeric"),
  );
  const categorical = profile.columnsProfile.filter(
    (c) => c.type === "Categorical" || c.type === "Boolean",
  );
  const temporal = profile.columnsProfile.filter((c) => c.type === "Datetime");
  const text = profile.columnsProfile.filter(
    (c) => c.type === "Identifier" || c.type === "Free text",
  );
  const download = () => {
    const headers = [
      "Variable",
      "Type",
      "Valid n",
      "Missing",
      "Mean",
      "Median",
      "Std dev",
      "Variance",
      "Min",
      "Q1",
      "Q3",
      "Max",
      "IQR",
      "Skewness",
      "Kurtosis",
      "Outliers",
      "Mode",
    ];
    const rows = profile.columnsProfile.map((c) => [
      c.name,
      c.type,
      c.valid,
      c.missing,
      c.mean,
      c.median,
      c.std,
      c.variance,
      c.min,
      c.q1,
      c.q3,
      c.max,
      c.iqr,
      c.skewness,
      c.kurtosis,
      c.outliers,
      c.mode,
    ]);
    const csv = [headers, ...rows]
      .map((row) =>
        row.map((v) => `"${safeCsvValue(v).replaceAll('"', '""')}"`).join(","),
      )
      .join("\n");
    downloadFile("statdash-descriptive.csv", csv, "text/csv");
  };
  return (
    <>
      <PageTitle
        title="Descriptive statistics"
        desc="Type-aware summaries with sample size, missingness, shape, and context."
      >
        <button className="btn" onClick={download}>
          <Download size={15} aria-hidden="true" /> Download CSV
        </button>
      </PageTitle>
      <Notice title="Missing-data strategy: available-case analysis">
        Each variable uses its valid observations, so n differs between rows.
        {level &&
          ` Mean intervals use the t distribution; median intervals use order statistics and cover at least ${level}.`}
      </Notice>
      {numeric.length > 0 && (
        <section className="panel">
          <CardHead
            title="Numeric variables"
            sub={`${numeric.length} eligible columns`}
          />
          <div className="table-scroll">
            <table className="num-table">
              <thead>
                <tr>
                  <th scope="col" className="row-ref">
                    Ref
                  </th>
                  <th>Variable</th>
                  <th>Valid n</th>
                  <th>Mean</th>
                  <th>Mean {level} CI</th>
                  <th>Median</th>
                  <th>Median {level} CI</th>
                  <th>Std.</th>
                  <th>Variance</th>
                  <th>Min</th>
                  <th>Q1</th>
                  <th>Q3</th>
                  <th>Max</th>
                  <th>Skew</th>
                  <th>Kurtosis</th>
                  <th>Outliers</th>
                </tr>
              </thead>
              <tbody>
                {numeric.map((c) => (
                  <tr
                    key={c.name}
                    className={
                      excluded.includes(c.name) ? "is-excluded" : undefined
                    }
                  >
                    <td className="row-ref">{ref(c.name)}</td>
                    <th scope="row">
                      <TypeMark
                        group={
                          excluded.includes(c.name)
                            ? "excluded"
                            : typeGroup(c.type)
                        }
                      />
                      <b className="col-name">{c.name}</b>
                    </th>
                    <td>{c.valid.toLocaleString()}</td>
                    <td>{fmt(c.mean)}</td>
                    <td>
                      {fmtInterval(
                        intervalOf(c.name)?.meanLower,
                        intervalOf(c.name)?.meanUpper,
                      )}
                    </td>
                    <td>{fmt(c.median)}</td>
                    <td>
                      {fmtInterval(
                        intervalOf(c.name)?.medianLower,
                        intervalOf(c.name)?.medianUpper,
                      )}
                    </td>
                    <td>{fmt(c.std)}</td>
                    <td>{fmt(c.variance)}</td>
                    <td>{fmt(typeof c.min === "number" ? c.min : null)}</td>
                    <td>{fmt(c.q1)}</td>
                    <td>{fmt(c.q3)}</td>
                    <td>{fmt(typeof c.max === "number" ? c.max : null)}</td>
                    <td>{fmt(c.skewness)}</td>
                    <td>{fmt(c.kurtosis)}</td>
                    <td>
                      {c.outliers ?? "—"} ({fmt(c.outlierPct)}%)
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
      {categorical.length > 0 && (
        <section className="panel">
          <CardHead
            title="Categorical and boolean variables"
            sub="Frequency-aware summaries"
          />
          <div className="table-scroll">
            <table className="num-table">
              <thead>
                <tr>
                  <th scope="col" className="row-ref">
                    Ref
                  </th>
                  <th>Variable</th>
                  <th>Valid n</th>
                  <th>Missing</th>
                  <th>Categories</th>
                  <th>Mode</th>
                  <th>Mode frequency</th>
                  <th>Mode %</th>
                  <th>Top categories</th>
                </tr>
              </thead>
              <tbody>
                {categorical.map((c) => (
                  <tr
                    key={c.name}
                    className={
                      excluded.includes(c.name) ? "is-excluded" : undefined
                    }
                  >
                    <td className="row-ref">{ref(c.name)}</td>
                    <th scope="row">
                      <TypeMark
                        group={
                          excluded.includes(c.name)
                            ? "excluded"
                            : typeGroup(c.type)
                        }
                      />
                      <b className="col-name">{c.name}</b>
                    </th>
                    <td>{c.valid.toLocaleString()}</td>
                    <td>{c.missing.toLocaleString()}</td>
                    <td>{c.unique.toLocaleString()}</td>
                    <td>{c.mode ?? "—"}</td>
                    <td>{c.modeFrequency?.toLocaleString() ?? "—"}</td>
                    <td>{fmt(c.modePercentage)}%</td>
                    <td className="wrap">
                      {c.topValues
                        ?.slice(0, 3)
                        .map((v) => `${v.label} (${fmt(v.percentage)}%)`)
                        .join(", ") ?? "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
      {temporal.length > 0 && (
        <section className="panel">
          <CardHead
            title="Datetime variables"
            sub="Range and inferred granularity"
          />
          <div className="table-scroll">
            <table className="num-table">
              <thead>
                <tr>
                  <th scope="col" className="row-ref">
                    Ref
                  </th>
                  <th>Variable</th>
                  <th>Valid n</th>
                  <th>Missing</th>
                  <th>Earliest</th>
                  <th>Latest</th>
                  <th>Time span</th>
                  <th>Granularity</th>
                  <th>Invalid parse</th>
                </tr>
              </thead>
              <tbody>
                {temporal.map((c) => (
                  <tr
                    key={c.name}
                    className={
                      excluded.includes(c.name) ? "is-excluded" : undefined
                    }
                  >
                    <td className="row-ref">{ref(c.name)}</td>
                    <th scope="row">
                      <TypeMark
                        group={
                          excluded.includes(c.name)
                            ? "excluded"
                            : typeGroup(c.type)
                        }
                      />
                      <b className="col-name">{c.name}</b>
                    </th>
                    <td>{c.valid.toLocaleString()}</td>
                    <td>{c.missing}</td>
                    <td>{c.earliest ?? "—"}</td>
                    <td>{c.latest ?? "—"}</td>
                    <td>{c.timeSpan ?? "—"}</td>
                    <td>{c.granularity ?? "—"}</td>
                    <td>{c.invalidParse}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
      {text.length > 0 && (
        <section className="panel">
          <CardHead title="Identifiers and text" sub="Limited profiling only" />
          <div className="table-scroll">
            <table className="num-table">
              <thead>
                <tr>
                  <th scope="col" className="row-ref">
                    Ref
                  </th>
                  <th>Variable</th>
                  <th>Type</th>
                  <th>Valid n</th>
                  <th>Missing</th>
                  <th>Unique</th>
                  <th>Uniqueness</th>
                  <th>Min length</th>
                  <th>Median length</th>
                  <th>Max length</th>
                </tr>
              </thead>
              <tbody>
                {text.map((c) => (
                  <tr
                    key={c.name}
                    className={
                      excluded.includes(c.name) ? "is-excluded" : undefined
                    }
                  >
                    <td className="row-ref">{ref(c.name)}</td>
                    <th scope="row">
                      <TypeMark
                        group={
                          excluded.includes(c.name)
                            ? "excluded"
                            : typeGroup(c.type)
                        }
                      />
                      <b className="col-name">{c.name}</b>
                    </th>
                    <td>{c.type}</td>
                    <td>{c.valid.toLocaleString()}</td>
                    <td>{c.missing}</td>
                    <td>{c.unique.toLocaleString()}</td>
                    <td>{fmt(c.uniquenessRatio * 100)}%</td>
                    <td>{c.minTextLength ?? "—"}</td>
                    <td>{c.medianTextLength ?? "—"}</td>
                    <td>{c.maxTextLength ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </>
  );
}
