import type { FilterOperator, FilterOption, FilterSpec } from "../types";

type Kind = FilterOption["kind"];

const labels: Record<FilterOperator, string> = {
  eq: "is",
  neq: "is not",
  in: "is one of",
  not_in: "is not one of",
  gt: ">",
  gte: "≥",
  lt: "<",
  lte: "≤",
  between: "between",
  is_missing: "is missing",
  not_missing: "is not missing",
};
const dateLabels: Partial<Record<FilterOperator, string>> = {
  gt: "after",
  gte: "on or after",
  lt: "before",
  lte: "on or before",
};

export function operatorLabel(operator: FilterOperator, kind?: Kind) {
  return (kind === "datetime" && dateLabels[operator]) || labels[operator];
}

/** One readable sentence per condition, as shown in the Key and reports. */
export function describeFilter(spec: FilterSpec, kind?: Kind) {
  const op = operatorLabel(spec.operator, kind);
  if (spec.operator === "is_missing" || spec.operator === "not_missing")
    return `${spec.column} ${op}`;
  if (spec.operator === "between")
    return `${spec.column} between ${spec.values?.[0]} and ${spec.values?.[1]}`;
  if (spec.operator === "in" || spec.operator === "not_in")
    return `${spec.column} ${op} ${(spec.values ?? []).join(", ")}`;
  return `${spec.column} ${op} ${spec.value}`;
}
