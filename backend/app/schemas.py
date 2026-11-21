from typing import Any, Generic, Literal, TypeVar

from pydantic import BaseModel, Field, field_validator

SemanticType = Literal[
    "Numeric continuous", "Numeric discrete", "Categorical", "Boolean",
    "Datetime", "Identifier", "Free text", "Unsupported or mixed",
]


class WarningItem(BaseModel):
    severity: Literal["critical", "warning", "info"]
    title: str
    detail: str
    code: str = "general"
    column: str | None = None


class TopValue(BaseModel):
    label: str
    value: int
    percentage: float
    ciLower: float | None = None
    ciUpper: float | None = None


class ColumnProfile(BaseModel):
    name: str
    type: SemanticType
    valid: int
    missing: int
    missingPct: float
    unique: int
    uniquenessRatio: float
    invalidParse: int = 0
    examples: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    mean: float | None = None
    median: float | None = None
    std: float | None = None
    variance: float | None = None
    min: float | str | None = None
    max: float | str | None = None
    q1: float | None = None
    q3: float | None = None
    iqr: float | None = None
    skewness: float | None = None
    kurtosis: float | None = None
    lowerFence: float | None = None
    upperFence: float | None = None
    outliers: int | None = None
    outlierPct: float | None = None
    mode: str | None = None
    modeFrequency: int | None = None
    modePercentage: float | None = None
    topValues: list[TopValue] | None = None
    earliest: str | None = None
    latest: str | None = None
    timeSpan: str | None = None
    granularity: str | None = None
    minTextLength: int | None = None
    medianTextLength: float | None = None
    maxTextLength: int | None = None


class DatasetProfile(BaseModel):
    sessionId: str
    expiresAt: str
    filename: str
    sheet: str | None = None
    rows: int
    columns: int
    missingCells: int
    duplicates: int
    memory: str
    analyzedAt: str
    parsingOptions: dict[str, Any]
    columnsProfile: list[ColumnProfile]
    warnings: list[WarningItem]
    preview: list[dict[str, Any]]


class HistogramBin(BaseModel):
    start: float
    end: float
    count: int


class DistributionResult(BaseModel):
    column: str
    valid_n: int
    histogram: list[HistogramBin]


class CategoryDistribution(BaseModel):
    column: str
    n: int | None = None
    level: float | None = None
    values: list[TopValue]


class DescriptiveInterval(BaseModel):
    column: str
    n: int
    level: float
    mean: float
    meanLower: float | None = None
    meanUpper: float | None = None
    median: float
    medianLower: float | None = None
    medianUpper: float | None = None
    medianCoverage: float | None = None


class DatetimeBucket(BaseModel):
    label: str
    count: int


class DatetimeDistribution(BaseModel):
    column: str
    buckets: list[DatetimeBucket]


class ScatterPoint(BaseModel):
    x: float
    y: float


class ScatterResult(BaseModel):
    left: str
    right: str
    points: list[ScatterPoint]


class QQPoint(BaseModel):
    theoretical: float
    observed: float


class NormalityResult(BaseModel):
    column: str
    eligible: bool
    valid_n: int
    excluded_n: int
    tested_n: int | None = None
    sampled: bool | None = None
    statistic: float | None = None
    p_value: float | None = None
    alpha: float | None = None
    decision: str | None = None
    interpretation: str | None = None
    warning: str | None = None
    qq: list[QQPoint] | None = None


class CorrelationRelationship(BaseModel):
    left: str
    right: str
    coefficient: float
    p_value: float
    n: int


class CorrelationResult(BaseModel):
    method: Literal["pearson", "spearman"]
    columns: list[str]
    coefficients: list[list[float | None]]
    p_values: list[list[float | None]]
    sample_sizes: list[list[int]]
    relationships: list[CorrelationRelationship]
    missing_strategy: str
    truncated: bool
    warning: str


class SchemaUpdate(BaseModel):
    overrides: dict[str, SemanticType] = Field(default_factory=dict)
    excluded: list[str] = Field(default_factory=list)


FilterOperator = Literal["eq", "neq", "in", "not_in", "gt", "gte", "lt", "lte", "between", "is_missing", "not_missing"]


class FilterSpec(BaseModel):
    column: str = Field(min_length=1, max_length=300)
    operator: FilterOperator
    value: str | float | None = None
    values: list[str | float] = Field(default_factory=list, max_length=200)


class FilterOption(BaseModel):
    column: str
    type: SemanticType
    kind: Literal["numeric", "datetime", "text"]
    values: list[str] | None = None
    truncated: bool | None = None
    min: float | None = None
    max: float | None = None
    earliest: str | None = None
    latest: str | None = None


class FilterSummary(BaseModel):
    conditions: list[FilterSpec]
    rowsBefore: int
    rowsAfter: int


class ComparisonSpec(BaseModel):
    outcome: str = Field(min_length=1, max_length=300)
    group: str = Field(min_length=1, max_length=300)
    method: Literal["auto", "parametric", "nonparametric"] = "auto"


class GroupSummary(BaseModel):
    label: str
    n: int
    mean: float
    meanLower: float | None = None
    meanUpper: float | None = None
    sd: float
    median: float
    q1: float
    q3: float
    shapiroP: float | None = None


class EffectSize(BaseModel):
    name: str
    value: float
    lower: float | None = None
    upper: float | None = None
    magnitude: str | None = None


class Difference(BaseModel):
    label: str
    estimate: float
    lower: float | None = None
    upper: float | None = None


class PosthocPair(BaseModel):
    a: str
    b: str
    statistic: float
    statisticLabel: str
    pValue: float
    pAdjusted: float | None = None
    estimate: float | None = None


class VarianceCheck(BaseModel):
    test: str
    statistic: float
    pValue: float


class ComparisonResult(BaseModel):
    outcome: str
    group: str
    method: str
    status: Literal["ok", "error"]
    message: str | None = None
    methodLabel: str | None = None
    selection: str | None = None
    selectionReason: str | None = None
    n: int | None = None
    level: float | None = None
    alpha: float | None = None
    groups: list[GroupSummary] = Field(default_factory=list)
    droppedGroups: list[dict[str, Any]] = Field(default_factory=list)
    variance: VarianceCheck | None = None
    statistic: float | None = None
    statisticLabel: str | None = None
    df: list[float] | None = None
    pValue: float | None = None
    pAdjusted: float | None = None
    decision: str | None = None
    effect: EffectSize | None = None
    difference: Difference | None = None
    posthoc: list[PosthocPair] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class CrosstabSpec(BaseModel):
    row: str = Field(min_length=1, max_length=300)
    column: str = Field(min_length=1, max_length=300)


class OddsRatio(BaseModel):
    estimate: float
    lower: float | None = None
    upper: float | None = None
    kind: str


class CrosstabResult(BaseModel):
    row: str
    column: str
    status: Literal["ok", "error"]
    message: str | None = None
    method: str | None = None
    methodLabel: str | None = None
    selectionReason: str | None = None
    statistic: float | None = None
    statisticLabel: str | None = None
    df: list[float] | None = None
    pValue: float | None = None
    pAdjusted: float | None = None
    decision: str | None = None
    n: int | None = None
    level: float | None = None
    alpha: float | None = None
    rowLevels: list[str] = Field(default_factory=list)
    columnLevels: list[str] = Field(default_factory=list)
    counts: list[list[int]] = Field(default_factory=list)
    expected: list[list[float]] = Field(default_factory=list)
    residuals: list[list[float]] = Field(default_factory=list)
    rowTotals: list[int] = Field(default_factory=list)
    columnTotals: list[int] = Field(default_factory=list)
    lowExpectedShare: float | None = None
    effect: EffectSize | None = None
    oddsRatio: OddsRatio | None = None
    warnings: list[str] = Field(default_factory=list)


class RegressionSpec(BaseModel):
    outcome: str = Field(min_length=1, max_length=300)
    predictors: list[str] = Field(min_length=1, max_length=10)


class RegressionTerm(BaseModel):
    term: str
    predictor: str | None = None
    level: str | None = None
    estimate: float
    se: float
    t: float | None = None
    pValue: float | None = None
    lower: float
    upper: float
    standardized: float | None = None
    vif: float | None = None


class ResidualPoint(BaseModel):
    fitted: float
    residual: float


class RegressionResult(BaseModel):
    outcome: str
    predictors: list[str]
    status: Literal["ok", "error"]
    message: str | None = None
    n: int | None = None
    parameters: int | None = None
    level: float | None = None
    alpha: float | None = None
    terms: list[RegressionTerm] = Field(default_factory=list)
    references: dict[str, str] = Field(default_factory=dict)
    rSquared: float | None = None
    adjRSquared: float | None = None
    fStatistic: float | None = None
    df: list[float] | None = None
    pValue: float | None = None
    residualSE: float | None = None
    residualShapiroP: float | None = None
    residualPoints: list[ResidualPoint] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class MultipleTesting(BaseModel):
    method: Literal["holm", "bh", "none"]
    tests: int


class AnalysisConfig(BaseModel):
    selectedColumns: list[str] = Field(default_factory=list)
    excludedColumns: list[str] = Field(default_factory=list)
    significanceLevel: float = Field(default=0.05, gt=0, lt=1)
    correlationMethod: Literal["pearson", "spearman"] = "pearson"
    normalitySampleLimit: int = Field(default=5000, ge=3, le=5000)
    randomSeed: int = Field(default=42, ge=0, le=2**32 - 1)
    topCategories: int = Field(default=10, ge=1, le=50)
    missingStrategy: Literal["available_case", "listwise"] = "available_case"
    filters: list[FilterSpec] = Field(default_factory=list, max_length=10)
    comparisons: list[ComparisonSpec] = Field(default_factory=list, max_length=10)
    crosstabs: list[CrosstabSpec] = Field(default_factory=list, max_length=10)
    regressions: list[RegressionSpec] = Field(default_factory=list, max_length=5)
    pAdjust: Literal["holm", "bh", "none"] = "holm"


class AnalysisResult(BaseModel):
    generatedAt: str
    config: AnalysisConfig
    profile: DatasetProfile
    normality: list[NormalityResult]
    correlation: CorrelationResult
    distributions: list[DistributionResult]
    categoricalDistributions: list[CategoryDistribution]
    datetimeDistributions: list[DatetimeDistribution]
    scatter: ScatterResult | None = None
    intervals: list[DescriptiveInterval] = Field(default_factory=list)
    filter: FilterSummary | None = None
    filterOptions: list[FilterOption] = Field(default_factory=list)
    comparisons: list[ComparisonResult] = Field(default_factory=list)
    crosstabs: list[CrosstabResult] = Field(default_factory=list)
    regressions: list[RegressionResult] = Field(default_factory=list)
    multipleTesting: MultipleTesting | None = None


T = TypeVar("T")


class ApiEnvelope(BaseModel, Generic[T]):
    success: bool
    requestId: str
    data: T


class ReportConfig(BaseModel):
    title: str = Field(default="Statistical Profile", max_length=180)
    subtitle: str = Field(default="Exploratory data analysis", max_length=240)
    organization: str = Field(default="", max_length=120)
    logoDataUrl: str | None = Field(default=None, max_length=1_500_000)
    includedSections: list[str] = Field(default_factory=lambda: [
        "metadata", "quality", "types", "descriptive", "missingness", "outliers",
        "normality", "correlation", "comparisons", "crosstabs", "regressions", "charts", "limitations",
    ])

    @field_validator("includedSections")
    @classmethod
    def sections_are_known(cls, value: list[str]) -> list[str]:
        allowed = {"metadata", "quality", "types", "descriptive", "missingness", "outliers", "normality", "correlation", "comparisons", "crosstabs", "regressions", "charts", "limitations"}
        return [section for section in value if section in allowed]

    @field_validator("logoDataUrl")
    @classmethod
    def logo_is_safe_image(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith(("data:image/png;base64,", "data:image/jpeg;base64,")):
            raise ValueError("Logo must be a PNG or JPEG data URL.")
        return value


class ReportRequest(BaseModel):
    report: ReportConfig = Field(default_factory=ReportConfig)
