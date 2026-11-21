import { AlertTriangle, Info } from "lucide-react";
import type { DatasetProfile } from "../types";
import {
  CardHead,
  Figures,
  PageTitle,
  TypeLabel,
  columnLetter,
  fmt,
} from "../components/ui";

export function Quality({
  profile,
  excluded = [],
}: {
  profile: DatasetProfile;
  excluded?: string[];
}) {
  const severe = profile.warnings.filter((w) => w.severity !== "info");
  const notices = profile.warnings.length - severe.length;
  const cells = profile.rows * profile.columns;
  const valid = cells - profile.missingCells;
  const completeness = cells ? (valid / cells) * 100 : 100;
  return (
    <>
      <PageTitle
        title="Data quality"
        desc="Completeness, uniqueness, and parse validity per column. Findings are reported; nothing is changed."
      />
      <Figures
        items={[
          {
            label: "Warnings",
            value: String(severe.length),
            note: severe.length ? "Review recommended" : "None",
            warn: severe.length > 0,
          },
          {
            label: "Notices",
            value: String(notices),
            note: "Context and exclusions",
          },
          {
            label: "Duplicates",
            value: profile.duplicates.toLocaleString(),
            note: "Preserved, never deleted",
          },
          {
            label: "Completeness",
            value: `${fmt(completeness)}%`,
            note: `${valid.toLocaleString()} valid cells`,
          },
        ]}
      />
      {profile.warnings.length > 0 && (
        <section className="panel">
          <CardHead title="Findings" sub="Most severe first" />
          <ul className="finding-list">
            {[
              ...severe,
              ...profile.warnings.filter((w) => w.severity === "info"),
            ].map((w, i) => (
              <li key={`${w.code}-${i}`} className={w.severity}>
                {w.severity === "info" ? (
                  <Info size={16} aria-hidden="true" />
                ) : (
                  <AlertTriangle size={16} aria-hidden="true" />
                )}
                <p>
                  <b>
                    {w.title}
                    {w.column && <code>{w.column}</code>}
                  </b>
                  <span>{w.detail}</span>
                </p>
              </li>
            ))}
          </ul>
        </section>
      )}
      <section className="panel">
        <CardHead
          title="Column diagnostics"
          sub="Missingness, uniqueness, parse validity"
        />
        <div className="table-scroll">
          <table className="num-table">
            <thead>
              <tr>
                <th scope="col" className="row-ref">
                  Ref
                </th>
                <th scope="col">Column</th>
                <th scope="col">Type</th>
                <th scope="col">Valid</th>
                <th scope="col">Missing</th>
                <th scope="col">Unique</th>
                <th scope="col">Invalid parse</th>
                <th scope="col">Status</th>
              </tr>
            </thead>
            <tbody>
              {profile.columnsProfile.map((c, i) => {
                const review = c.warnings.length > 0 || c.missing > 0;
                return (
                  <tr
                    key={c.name}
                    className={
                      excluded.includes(c.name) ? "is-excluded" : undefined
                    }
                  >
                    <th scope="row" className="row-ref">
                      {columnLetter(i)}
                    </th>
                    <td>
                      <b className="col-name">{c.name}</b>
                    </td>
                    <td>
                      <TypeLabel
                        type={c.type}
                        excluded={excluded.includes(c.name)}
                      />
                    </td>
                    <td>{c.valid.toLocaleString()}</td>
                    <td>
                      {c.missing.toLocaleString()}{" "}
                      <small>({fmt(c.missingPct)}%)</small>
                    </td>
                    <td>{c.unique.toLocaleString()}</td>
                    <td>{c.invalidParse.toLocaleString()}</td>
                    <td>
                      <span className={`status ${review ? "review" : "good"}`}>
                        {c.warnings[0] ??
                          (c.missing ? "Missing values" : "Ready")}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}
