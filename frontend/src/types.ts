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
export interface ComparisonSpec {
  outcome: string;
  group: string;
  method: "auto" | "parametric" | "nonparametric";
}
export interface GroupSummary {
  label: string;
  n: number;
  mean: number;
  meanLower?: number | null;
  meanUpper?: number | null;
  sd: number;
  median: number;
  q1: number;
  q3: number;
  shapiroP?: number | null;
}
export interface EffectSize {
  name: string;
  value: number;
  lower?: number | null;
  upper?: number | null;
  magnitude?: string | null;
}
export interface ComparisonResult {
  outcome: string;
  group: string;
  method: string;
  status: "ok" | "error";
  message?: string | null;
  methodLabel?: string | null;
  selection?: string | null;
  selectionReason?: string | null;
  n?: number | null;
  level?: number | null;
  alpha?: number | null;
  groups: GroupSummary[];
  droppedGroups: { label: string; n: number }[];
  variance?: { test: string; statistic: number; pValue: number } | null;
  statistic?: number | null;
  statisticLabel?: string | null;
  df?: number[] | null;
  pValue?: number | null;
  pAdjusted?: number | null;
  decision?: string | null;
  effect?: EffectSize | null;
  difference?: {
    label: string;
    estimate: number;
    lower?: number | null;
    upper?: number | null;
  } | null;
  posthoc: {
    a: string;
    b: string;
    statistic: number;
    statisticLabel: string;
    pValue: number;
    pAdjusted?: number | null;
    estimate?: number | null;
  }[];
  warnings: string[];
}
export interface CrosstabSpec {
  row: string;
  column: string;
}
export interface CrosstabResult {
  row: string;
  column: string;
  status: "ok" | "error";
  message?: string | null;
  method?: string | null;
  methodLabel?: string | null;
  selectionReason?: string | null;
  statistic?: number | null;
  statisticLabel?: string | null;
  df?: number[] | null;
  pValue?: number | null;
  pAdjusted?: number | null;
  decision?: string | null;
  n?: number | null;
  level?: number | null;
  alpha?: number | null;
  rowLevels: string[];
  columnLevels: string[];
  counts: number[][];
  expected: number[][];
  residuals: number[][];
  rowTotals: number[];
  columnTotals: number[];
  lowExpectedShare?: number | null;
  effect?: EffectSize | null;
  oddsRatio?: {
    estimate: number;
    lower?: number | null;
    upper?: number | null;
    kind: string;
  } | null;
  warnings: string[];
}
export interface RegressionSpec {
  outcome: string;
  predictors: string[];
}
export interface RegressionTerm {
  term: string;
  predictor?: string | null;
  level?: string | null;
  estimate: number;
  se: number;
  t?: number | null;
  pValue?: number | null;
  lower: number;
  upper: number;
  standardized?: number | null;
  vif?: number | null;
}
export interface RegressionResult {
  outcome: string;
  predictors: string[];
  status: "ok" | "error";
  message?: string | null;
  n?: number | null;
  parameters?: number | null;
  level?: number | null;
  alpha?: number | null;
  terms: RegressionTerm[];
  references: Record<string, string>;
  rSquared?: number | null;
  adjRSquared?: number | null;
  fStatistic?: number | null;
  df?: number[] | null;
  pValue?: number | null;
  residualSE?: number | null;
  residualShapiroP?: number | null;
  residualPoints: { fitted: number; residual: number }[];
  warnings: string[];
}
export interface MultipleTesting {
  method: "holm" | "bh" | "none";
  tests: number;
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
  comparisons?: ComparisonSpec[];
  crosstabs?: CrosstabSpec[];
  regressions?: RegressionSpec[];
  pAdjust?: "holm" | "bh" | "none";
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
  comparisons?: ComparisonResult[];
  crosstabs?: CrosstabResult[];
  regressions?: RegressionResult[];
  multipleTesting?: MultipleTesting | null;
}
export interface ApiEnvelope<T> {
  success: boolean;
  requestId: string;
  data: T;
}
