import type { ColumnProfile, SemanticType } from "../types";
import { semanticTypes } from "../lib/api";
import { TypeLabel, TypeMark, columnLetter, typeGroup } from "./ui";

/** Shared by import review and the Schema review screen. */
export function SchemaTable({
  columns,
  overrides,
  excluded,
  onOverride,
  onExclude,
}: {
  columns: ColumnProfile[];
  overrides: Record<string, SemanticType>;
  excluded: string[];
  onOverride: (name: string, type: SemanticType) => void;
  onExclude: (name: string, excluded: boolean) => void;
}) {
  return (
    <div className="table-scroll">
      <table className="schema-table">
        <thead>
          <tr>
            <th scope="col" className="row-ref">
              Ref
            </th>
            <th scope="col">Column</th>
            <th scope="col">Detected</th>
            <th scope="col">Final type</th>
            <th scope="col">Examples</th>
            <th scope="col">Exclude</th>
          </tr>
        </thead>
        <tbody>
          {columns.map((c, i) => {
            const out = excluded.includes(c.name);
            const final = overrides[c.name] ?? c.type;
            return (
              <tr key={c.name} className={out ? "is-excluded" : undefined}>
                <th scope="row" className="row-ref">
                  {columnLetter(i)}
                </th>
                <td>
                  <b className="col-name">{c.name}</b>
                  {out && <span className="void">Excluded</span>}
                </td>
                <td>
                  <TypeLabel type={c.type} />
                </td>
                <td>
                  <span className="type-select">
                    <TypeMark group={out ? "excluded" : typeGroup(final)} />
                    <select
                      aria-label={`Type for ${c.name}`}
                      value={final}
                      onChange={(e) =>
                        onOverride(c.name, e.target.value as SemanticType)
                      }
                    >
                      {semanticTypes.map((t) => (
                        <option key={t}>{t}</option>
                      ))}
                    </select>
                  </span>
                </td>
                <td className="examples">{c.examples.join(", ") || "—"}</td>
                <td>
                  <input
                    aria-label={`Exclude ${c.name}`}
                    type="checkbox"
                    checked={out}
                    onChange={(e) => onExclude(c.name, e.target.checked)}
                  />
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
