export type Severity = "critical" | "warning" | "info";
export type SemanticType =
  | "Numeric continuous"
  | "Numeric discrete"
  | "Categorical"
  | "Boolean"
  | "Datetime"
  | "Identifier"
  | "Free text"
  | "Unsupported or mixed";

export interface WarningItem {
  severity: Severity;
  title: string;
  detail: string;
  code: string;
  column?: string;
}
export interface TopValue {
  label: string;
  value: number;
  percentage: number;
  ciLower?: number | null;
  ciUpper?: number | null;
}
export interface ColumnProfile {
  name: string;
  type: SemanticType;
  valid: number;
  missing: number;
  missingPct: number;
  unique: number;
  uniquenessRatio: number;
  invalidParse: number;
  examples: string[];
  warnings: string[];
  mean?: number;
  median?: number;
  std?: number;
  variance?: number;
  min?: number | string;
  max?: number | string;
  q1?: number;
  q3?: number;
  iqr?: number;
  skewness?: number;
  kurtosis?: number;
  lowerFence?: number;
  upperFence?: number;
  outliers?: number;
  outlierPct?: number;
  mode?: string;
  modeFrequency?: number;
  modePercentage?: number;
  topValues?: TopValue[];
  earliest?: string;
  latest?: string;
  timeSpan?: string;
  granularity?: string;
  minTextLength?: number;
  medianTextLength?: number;
  maxTextLength?: number;
}
export interface DatasetProfile {
  sessionId: string;
  expiresAt: string;
  filename: string;
  sheet?: string;
  rows: number;
  columns: number;
  missingCells: number;
  duplicates: number;
  memory: string;
  analyzedAt: string;
  parsingOptions: Record<string, unknown>;
  columnsProfile: ColumnProfile[];
  warnings: WarningItem[];
  preview: Record<string, string | number | boolean | null>[];
}
export interface NormalityResult {
  column: string;
  eligible: boolean;
  valid_n: number;
  excluded_n: number;
  tested_n?: number;
  sampled?: boolean;
  statistic?: number;
  p_value?: number;
  alpha?: number;
  decision?: string;
  interpretation?: string;
  warning?: string;
  qq?: { theoretical: number; observed: number }[];
}
export interface CorrelationResult {
  method: "pearson" | "spearman";
  columns: string[];
  coefficients: (number | null)[][];
  p_values: (number | null)[][];
  sample_sizes: number[][];
  relationships: {
    left: string;
    right: string;
    coefficient: number;
    p_value: number;
    n: number;
  }[];
  missing_strategy: string;
  truncated: boolean;
  warning: string;
}
export interface DistributionResult {
  column: string;
  valid_n: number;
  histogram: { start: number; end: number; count: number }[];
}
export interface CategoryDistribution {
  column: string;
  n?: number;
  level?: number;
  values: TopValue[];
}
export interface DescriptiveInterval {
  column: string;
  n: number;
  level: number;
  mean: number;
  meanLower?: number | null;
  meanUpper?: number | null;
  median: number;
  medianLower?: number | null;
  medianUpper?: number | null;
  medianCoverage?: number | null;
}
export interface DatetimeDistribution {
  column: string;
  buckets: { label: string; count: number }[];
}
export interface ScatterResult {
  left: string;
  right: string;
  points: { x: number; y: number }[];
}
export type FilterOperator =
  | "eq"
  | "neq"
  | "in"
  | "not_in"
  | "gt"
  | "gte"
  | "lt"
  | "lte"
  | "between"
  | "is_missing"
  | "not_missing";
export interface FilterSpec {
  column: string;
  operator: FilterOperator;
  value?: string | number | null;
  values?: (string | number)[];
}
export interface FilterOption {
  column: string;
  type: SemanticType;
  kind: "numeric" | "datetime" | "text";
  values?: string[] | null;
  truncated?: boolean | null;
  min?: number | null;
  max?: number | null;
  earliest?: string | null;
  latest?: string | null;
}
export interface FilterSummary {
  conditions: FilterSpec[];
  rowsBefore: number;
  rowsAfter: number;
}
export interface AnalysisConfig {
  selectedColumns: string[];
  excludedColumns: string[];
  significanceLevel: number;
  correlationMethod: "pearson" | "spearman";
  normalitySampleLimit: number;
  randomSeed: number;
  topCategories: number;
  missingStrategy: "available_case" | "listwise";
  filters?: FilterSpec[];
}
export interface AnalysisResult {
  generatedAt: string;
  config: AnalysisConfig;
  profile: DatasetProfile;
  normality: NormalityResult[];
  correlation: CorrelationResult;
  distributions: DistributionResult[];
  categoricalDistributions: CategoryDistribution[];
  datetimeDistributions: DatetimeDistribution[];
  scatter?: ScatterResult;
  intervals?: DescriptiveInterval[];
  filter?: FilterSummary | null;
  filterOptions?: FilterOption[];
}
export interface ApiEnvelope<T> {
  success: boolean;
  requestId: string;
  data: T;
}
