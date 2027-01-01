import type { ReactNode } from "react";
import { AlertTriangle, Info, Moon, Sun } from "lucide-react";
import type {
  AnalysisConfig,
  ColumnProfile,
  DatasetProfile,
  FilterOption,
  FilterSummary,
  SemanticType,
} from "../types";
import { SOURCE_URL } from "../lib/api";
import { DEMO } from "../lib/demo";
import { describeFilter } from "../lib/filters";
import { useTheme } from "../lib/theme";

/* ---------- formatting ---------- */

export function fmt(value: number | null | undefined, digits = 2) {
  return value == null || !Number.isFinite(value)
    ? "—"
    : value.toLocaleString(undefined, { maximumFractionDigits: digits });
}

/** "low to high", or a dash when the interval is undefined. */
export function fmtInterval(
  low: number | null | undefined,
  high: number | null | undefined,
  digits = 2,
) {
  return low == null || high == null
    ? "—"
    : `${fmt(low, digits)} to ${fmt(high, digits)}`;
}

/** p-values: "0.031" / "< 0.001"; with `sign`, "= 0.031" / "< 0.001" for use after "p". */
export function fmtP(value: number | null | undefined, sign = false) {
  if (value == null || !Number.isFinite(value)) return "—";
  if (value < 0.001) return "< 0.001";
  return `${sign ? "= " : ""}${value.toLocaleString(undefined, {
    minimumFractionDigits: 3,
    maximumFractionDigits: 3,
  })}`;
}

/** 0.95 -> "95%" */
export function fmtLevel(level: number | null | undefined) {
  return level == null ? "" : `${fmt(level * 100, 1)}%`;
}

/* ---------- semantic type symbols ---------- */

export type TypeGroup =
  "numeric" | "categorical" | "datetime" | "text" | "mixed" | "excluded";

export const typeGroupLabel: Record<TypeGroup, string> = {
  numeric: "Numeric",
  categorical: "Categorical / boolean",
  datetime: "Datetime",
  text: "Identifier / text",
  mixed: "Unsupported or mixed",
  excluded: "Excluded",
};

export function typeGroup(type: SemanticType): TypeGroup {
  if (type.startsWith("Numeric")) return "numeric";
  if (type === "Categorical" || type === "Boolean") return "categorical";
  if (type === "Datetime") return "datetime";
  if (type === "Unsupported or mixed") return "mixed";
  return "text";
}

/** The map symbol for a semantic type: one colour per group, used on every screen. */
export function TypeMark({ group }: { group: TypeGroup }) {
  return <i className={`type-mark t-${group}`} aria-hidden="true" />;
}

export function TypeLabel({
  type,
  excluded = false,
}: {
  type: SemanticType;
  excluded?: boolean;
}) {
  const group = excluded ? "excluded" : typeGroup(type);
  return (
    <span className={`type-label t-${group}`}>
      <TypeMark group={group} />
      {type}
    </span>
  );
}

/* ---------- shell ---------- */

export function Brand() {
  return (
    <span className="brand">
      <svg
        className="brand-mark"
        viewBox="0 0 20 20"
        width="20"
        height="20"
        aria-hidden="true"
      >
        <rect x="1" y="1" width="18" height="18" fill="none" />
        <path d="M10 1v18M1 10h18" />
        <rect x="10" y="10" width="9" height="9" className="brand-cell" />
      </svg>
      StatDash
    </span>
  );
}

export function ThemeToggle() {
  const [theme, toggle] = useTheme();
  const dark = theme === "dark";
  return (
    <button
      className="band-icon"
      aria-label={dark ? "Switch to light theme" : "Switch to dark theme"}
      title={dark ? "Light theme" : "Dark theme"}
      onClick={toggle}
    >
      {dark ? <Sun size={17} /> : <Moon size={17} />}
    </button>
  );
}

/** The sheet-title band: where you are, what is loaded, and how long it lasts. */
export function Band({
  sheet,
  children,
  actions,
  lead,
}: {
  sheet: string;
  children?: ReactNode;
  actions?: ReactNode;
  lead?: ReactNode;
}) {
  return (
    <header className="band">
      {lead}
      <Brand />
      <span className="band-sheet">{sheet}</span>
      <div className="band-title">{children}</div>
      <div className="band-actions">
        <ThemeToggle />
        {actions}
      </div>
    </header>
  );
}

/* ---------- page furniture ---------- */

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
      {children && <div className="page-controls">{children}</div>}
    </div>
  );
}

export function CardHead({
  title,
  sub,
  children,
}: {
  title: string;
  sub?: string;
  children?: ReactNode;
}) {
  return (
    <div className="card-head">
      <div>
        <h2>{title}</h2>
        {sub && <p>{sub}</p>}
      </div>
      {children}
    </div>
  );
}

/** A ruled row of headline figures. */
export function Figures({
  items,
}: {
  items: { label: string; value: string; note?: string; warn?: boolean }[];
}) {
  return (
    <dl className="figures">
      {items.map((item) => (
        <div key={item.label}>
          <dt>{item.label}</dt>
          <dd>{item.value}</dd>
          {item.note && (
            <dd className={item.warn ? "fig-note warn-text" : "fig-note"}>
              {item.warn && <AlertTriangle size={13} aria-hidden="true" />}
              {item.note}
            </dd>
          )}
        </div>
      ))}
    </dl>
  );
}

export function Notice({
  tone = "info",
  title,
  children,
}: {
  tone?: "info" | "warning";
  title?: string;
  children?: ReactNode;
}) {
  return (
    <div className={`notice ${tone}`}>
      {tone === "warning" ? (
        <AlertTriangle size={17} aria-hidden="true" />
      ) : (
        <Info size={17} aria-hidden="true" />
      )}
      <p>
        {title && <b>{title}</b>}
        {children && <span>{children}</span>}
      </p>
    </div>
  );
}

/* ---------- the key ---------- */

const methodLabel = { pearson: "Pearson", spearman: "Spearman" } as const;
const strategyLabel = {
  available_case: "Available case",
  listwise: "Listwise",
} as const;

export function KeyPanel({
  columns,
  excluded = [],
  config,
  filter,
  filterOptions = [],
  children,
}: {
  columns?: ColumnProfile[];
  excluded?: string[];
  config?: AnalysisConfig;
  filter?: FilterSummary | null;
  filterOptions?: FilterOption[];
  children?: ReactNode;
}) {
  const counts = new Map<TypeGroup, number>();
  for (const column of columns ?? []) {
    const group = excluded.includes(column.name)
      ? "excluded"
      : typeGroup(column.type);
    counts.set(group, (counts.get(group) ?? 0) + 1);
  }
  return (
    <aside className="key" aria-label="Key">
      <h2 className="key-title">Key</h2>
      <dl className="key-list">
        {(Object.keys(typeGroupLabel) as TypeGroup[])
          .filter((group) => !columns || counts.has(group))
          .map((group) => (
            <div key={group}>
              <dt>
                <TypeMark group={group} />
                {typeGroupLabel[group]}
              </dt>
              {columns && <dd>{counts.get(group)}</dd>}
            </div>
          ))}
      </dl>
      {filter && (
        <>
          <h2 className="key-title">Filtered rows</h2>
          <dl className="key-list">
            <div>
              <dt>Rows analysed</dt>
              <dd>
                {filter.rowsAfter.toLocaleString()} of{" "}
                {filter.rowsBefore.toLocaleString()}
              </dd>
            </div>
          </dl>
          <ul className="key-filters">
            {filter.conditions.map((spec, i) => (
              <li key={i}>
                {describeFilter(
                  spec,
                  filterOptions.find((o) => o.column === spec.column)?.kind,
                )}
              </li>
            ))}
          </ul>
        </>
      )}
      {config && (
        <>
          <h2 className="key-title">Assumed</h2>
          <dl className="key-list">
            <div>
              <dt>Significance α</dt>
              <dd>{fmt(config.significanceLevel, 3)}</dd>
            </div>
            <div>
              <dt>Correlation</dt>
              <dd>{methodLabel[config.correlationMethod]}</dd>
            </div>
            <div>
              <dt>Missing data</dt>
              <dd>{strategyLabel[config.missingStrategy]}</dd>
            </div>
            <div>
              <dt>Normality sample</dt>
              <dd>≤ {config.normalitySampleLimit.toLocaleString()}</dd>
            </div>
            <div>
              <dt>Random seed</dt>
              <dd>{config.randomSeed}</dd>
            </div>
          </dl>
        </>
      )}
      {children}
      <p className="key-source">
        <a href={SOURCE_URL} target="_blank" rel="noreferrer">
          Source code
        </a>{" "}
        (AGPL-3.0)
        {DEMO && (
          <>
            {" · "}
            <a href={`${import.meta.env.BASE_URL}licenses.txt`}>Licenses</a>
          </>
        )}
      </p>
    </aside>
  );
}

/* ---------- grid-referenced data table ---------- */

export function columnLetter(index: number) {
  let label = "";
  for (let n = index + 1; n > 0; n = Math.floor((n - 1) / 26)) {
    label = String.fromCharCode(65 + ((n - 1) % 26)) + label;
  }
  return label;
}

export function DataTable({
  rows,
  columns,
  excluded = [],
  totalRows,
  limit = 100,
}: {
  rows: DatasetProfile["preview"];
  columns?: ColumnProfile[];
  excluded?: string[];
  totalRows?: number;
  limit?: number;
}) {
  const keys = Object.keys(rows[0] ?? {});
  const shown = rows.slice(0, limit);
  const typeOf = new Map(columns?.map((c) => [c.name, c.type]));
  if (!keys.length) {
    return <p className="empty-compact">No rows to preview.</p>;
  }
  return (
    <div className="ref-table">
      <p className="guide">
        Showing rows 1–{shown.length.toLocaleString()} of{" "}
        {(totalRows ?? rows.length).toLocaleString()} · columns A{" "}
        <b>{keys[0]}</b> – {columnLetter(keys.length - 1)} <b>{keys.at(-1)}</b>
      </p>
      <div className="table-scroll">
        <table>
          <thead>
            <tr className="ref-row" aria-hidden="true">
              <th />
              {keys.map((key, i) => (
                <th key={key}>{columnLetter(i)}</th>
              ))}
            </tr>
            <tr>
              <th className="row-ref" scope="col">
                <span className="sr-only">Row</span>
              </th>
              {keys.map((key) => {
                const type = typeOf.get(key);
                const out = excluded.includes(key);
                const group = out ? "excluded" : type ? typeGroup(type) : null;
                return (
                  <th
                    key={key}
                    scope="col"
                    className={out ? "is-excluded" : undefined}
                  >
                    {group && <TypeMark group={group} />}
                    {key}
                  </th>
                );
              })}
            </tr>
          </thead>
          <tbody>
            {shown.map((row, i) => (
              <tr key={i}>
                <th className="row-ref" scope="row">
                  {i + 1}
                </th>
                {keys.map((key) => (
                  <td
                    key={key}
                    className={excluded.includes(key) ? "is-excluded" : ""}
                  >
                    {row[key] == null || row[key] === ""
                      ? "—"
                      : String(row[key])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
