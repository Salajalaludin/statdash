import type { ReactNode } from "react";
import { AlertTriangle, BarChart3 } from "lucide-react";
import type { DatasetProfile } from "../types";

export function Brand() {
  return (
    <div className="brand">
      <div className="brand-mark">
        <BarChart3 size={18} />
      </div>
      <span>StatDash</span>
      <b>v1.0</b>
    </div>
  );
}
export function fmt(value: number | null | undefined, digits = 2) {
  return value == null || !Number.isFinite(value)
    ? "—"
    : value.toLocaleString(undefined, { maximumFractionDigits: digits });
}

export function PageTitle({
  title,
  desc,
  children,
}: {
  title: string;
  desc: string;
  children?: ReactNode;
}) {
  return (
    <div className="page-title">
      <div>
        <h1>{title}</h1>
        <p>{desc}</p>
      </div>
      {children}
    </div>
  );
}
export function CardHead({
  title,
  sub,
  children,
}: {
  title: string;
  sub: string;
  children?: ReactNode;
}) {
  return (
    <div className="card-head">
      <div>
        <h2>{title}</h2>
        <p>{sub}</p>
      </div>
      {children}
    </div>
  );
}
export function Metric({
  icon,
  label,
  value,
  note,
  warn = false,
}: {
  icon: ReactNode;
  label: string;
  value: string;
  note: string;
  warn?: boolean;
}) {
  return (
    <article className="metric">
      <div>{icon}</div>
      <p>
        <span>{label}</span>
        <b>{value}</b>
        <small className={warn ? "warn-text" : ""}>
          {warn && <AlertTriangle size={12} />} {note}
        </small>
      </p>
    </article>
  );
}
export function DataTable({ rows }: { rows: DatasetProfile["preview"] }) {
  const keys = Object.keys(rows[0] ?? {});
  return (
    <div className="table-scroll">
      <table>
        <thead>
          <tr>
            {keys.map((k) => (
              <th key={k}>{k}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 100).map((row, i) => (
            <tr key={i}>
              {keys.map((key) => (
                <td key={key}>{String(row[key] ?? "—")}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
