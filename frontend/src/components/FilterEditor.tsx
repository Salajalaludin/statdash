import { Plus, X } from "lucide-react";
import type { FilterOperator, FilterOption, FilterSpec } from "../types";
import { fmt } from "./ui";
import { operatorLabel } from "../lib/filters";

type Kind = FilterOption["kind"];

const operatorsByKind: Record<Kind, FilterOperator[]> = {
  text: ["eq", "neq", "in", "not_in", "is_missing", "not_missing"],
  numeric: [
    "eq",
    "neq",
    "gt",
    "gte",
    "lt",
    "lte",
    "between",
    "is_missing",
    "not_missing",
  ],
  datetime: ["gt", "gte", "lt", "lte", "between", "is_missing", "not_missing"],
};

const day = (iso?: string | null) => (iso ? iso.slice(0, 10) : undefined);

function blank(option: FilterOption): FilterSpec {
  const operator = operatorsByKind[option.kind][0];
  return {
    column: option.column,
    operator,
    value: option.kind === "text" ? (option.values?.[0] ?? "") : null,
    values: [],
  };
}

export function FilterEditor({
  filters,
  options,
  onChange,
}: {
  filters: FilterSpec[];
  options: FilterOption[];
  onChange: (filters: FilterSpec[]) => void;
}) {
  const optionOf = (column: string) =>
    options.find((item) => item.column === column);
  const update = (index: number, next: FilterSpec) =>
    onChange(filters.map((item, i) => (i === index ? next : item)));
  if (!options.length) {
    return (
      <p className="empty-compact">
        No columns can be filtered in this dataset.
      </p>
    );
  }
  return (
    <div className="filter-editor">
      {filters.length === 0 && (
        <p className="filter-empty">
          No filter: every row is analysed. Add a condition to analyse one
          segment.
        </p>
      )}
      {filters.map((spec, index) => {
        const option = optionOf(spec.column);
        const kind = option?.kind ?? "text";
        const needsValue = !["is_missing", "not_missing"].includes(
          spec.operator,
        );
        const inputType = kind === "numeric" ? "number" : "date";
        const bounds =
          kind === "numeric"
            ? { min: option?.min ?? undefined, max: option?.max ?? undefined }
            : { min: day(option?.earliest), max: day(option?.latest) };
        return (
          <div
            className="filter-row"
            key={index}
            role="group"
            aria-label={`Filter ${index + 1}`}
          >
            <select
              aria-label={`Filter ${index + 1} column`}
              value={spec.column}
              onChange={(e) => {
                const next = optionOf(e.target.value);
                if (next) update(index, blank(next));
              }}
            >
              {options.map((item) => (
                <option key={item.column} value={item.column}>
                  {item.column}
                </option>
              ))}
            </select>
            <select
              aria-label={`Filter ${index + 1} condition`}
              value={spec.operator}
              onChange={(e) =>
                update(index, {
                  ...spec,
                  operator: e.target.value as FilterOperator,
                  value:
                    kind === "text" && option?.values?.length
                      ? (spec.value ?? option.values[0])
                      : spec.value,
                  values: [],
                })
              }
            >
              {operatorsByKind[kind].map((op) => (
                <option key={op} value={op}>
                  {operatorLabel(op, kind)}
                </option>
              ))}
            </select>
            <div className="filter-value">
              {needsValue &&
                kind === "text" &&
                (spec.operator === "in" || spec.operator === "not_in" ? (
                  <fieldset className="filter-choices">
                    <legend className="sr-only">
                      Values for filter {index + 1}
                    </legend>
                    {(option?.values ?? []).map((value) => (
                      <label key={value}>
                        <input
                          type="checkbox"
                          checked={(spec.values ?? []).includes(value)}
                          onChange={(e) =>
                            update(index, {
                              ...spec,
                              values: e.target.checked
                                ? [...(spec.values ?? []), value]
                                : (spec.values ?? []).filter(
                                    (item) => item !== value,
                                  ),
                            })
                          }
                        />
                        {value}
                      </label>
                    ))}
                  </fieldset>
                ) : (
                  <select
                    aria-label={`Filter ${index + 1} value`}
                    value={String(spec.value ?? "")}
                    onChange={(e) =>
                      update(index, { ...spec, value: e.target.value })
                    }
                  >
                    {(option?.values ?? []).map((value) => (
                      <option key={value}>{value}</option>
                    ))}
                  </select>
                ))}
              {needsValue &&
                kind !== "text" &&
                (spec.operator === "between" ? (
                  <>
                    <input
                      aria-label={`Filter ${index + 1} from`}
                      type={inputType}
                      {...bounds}
                      value={String(spec.values?.[0] ?? "")}
                      onChange={(e) =>
                        update(index, {
                          ...spec,
                          values: [e.target.value, spec.values?.[1] ?? ""],
                        })
                      }
                    />
                    <span>and</span>
                    <input
                      aria-label={`Filter ${index + 1} to`}
                      type={inputType}
                      {...bounds}
                      value={String(spec.values?.[1] ?? "")}
                      onChange={(e) =>
                        update(index, {
                          ...spec,
                          values: [spec.values?.[0] ?? "", e.target.value],
                        })
                      }
                    />
                  </>
                ) : (
                  <input
                    aria-label={`Filter ${index + 1} value`}
                    type={inputType}
                    {...bounds}
                    value={String(spec.value ?? "")}
                    onChange={(e) =>
                      update(index, { ...spec, value: e.target.value })
                    }
                  />
                ))}
              {needsValue && kind === "numeric" && (
                <small className="filter-range">
                  Range {fmt(option?.min)} to {fmt(option?.max)}
                </small>
              )}
              {needsValue && kind === "text" && option?.truncated && (
                <small className="filter-range">
                  Showing the 50 most frequent values
                </small>
              )}
            </div>
            <button
              className="btn icon"
              aria-label={`Remove filter ${index + 1}`}
              onClick={() => onChange(filters.filter((_, i) => i !== index))}
            >
              <X size={16} />
            </button>
          </div>
        );
      })}
      {filters.length < 10 && (
        <button
          className="btn"
          onClick={() => onChange([...filters, blank(options[0])])}
        >
          <Plus size={15} aria-hidden="true" /> Add condition
        </button>
      )}
    </div>
  );
}
