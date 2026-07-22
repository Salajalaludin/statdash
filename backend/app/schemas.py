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
    range: float | None = None
    iqr: float | None = None
    skewness: float | None = None
    kurtosis: float | None = None
    coefficientVariation: float | None = None
    lowerFence: float | None = None
    upperFence: float | None = None
    outliers: int | None = None
    outlierPct: float | None = None
    lowerOutliers: int | None = None
    upperOutliers: int | None = None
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
    emptyRows: int
    emptyColumns: int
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
    values: list[TopValue]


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


class AnalysisConfig(BaseModel):
    selectedColumns: list[str] = Field(default_factory=list)
    excludedColumns: list[str] = Field(default_factory=list)
    significanceLevel: float = Field(default=0.05, gt=0, lt=1)
    correlationMethod: Literal["pearson", "spearman"] = "pearson"
    normalitySampleLimit: int = Field(default=5000, ge=3, le=5000)
    randomSeed: int = Field(default=42, ge=0, le=2**32 - 1)
    topCategories: int = Field(default=10, ge=1, le=50)
    missingStrategy: Literal["available_case", "listwise"] = "available_case"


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


T = TypeVar("T")


class ApiEnvelope(BaseModel, Generic[T]):
    success: bool
    requestId: str
    data: T
    warnings: list[WarningItem] = Field(default_factory=list)


class NormalityRequest(BaseModel):
    columns: list[str] = Field(default_factory=list)
    alpha: float = Field(default=0.05, gt=0, lt=1)
    max_sample: int = Field(default=5000, ge=3, le=5000)
    random_seed: int = 42


class CorrelationRequest(BaseModel):
    columns: list[str] = Field(default_factory=list)
    method: Literal["pearson", "spearman"] = "pearson"


class ReportConfig(BaseModel):
    title: str = Field(default="Statistical Profile", max_length=180)
    subtitle: str = Field(default="Exploratory data analysis", max_length=240)
    organization: str = Field(default="", max_length=120)
    preparedFor: str = Field(default="", max_length=120)
    logoDataUrl: str | None = Field(default=None, max_length=1_500_000)
    includedSections: list[str] = Field(default_factory=lambda: [
        "metadata", "quality", "types", "descriptive", "missingness", "outliers",
        "normality", "correlation", "charts", "limitations",
    ])

    @field_validator("includedSections")
    @classmethod
    def sections_are_known(cls, value: list[str]) -> list[str]:
        allowed = {"metadata", "quality", "types", "descriptive", "missingness", "outliers", "normality", "correlation", "charts", "limitations"}
        return [section for section in value if section in allowed]

    @field_validator("logoDataUrl")
    @classmethod
    def logo_is_safe_image(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith(("data:image/png;base64,", "data:image/jpeg;base64,")):
            raise ValueError("Logo must be a PNG or JPEG data URL.")
        return value


class ReportRequest(BaseModel):
    report: ReportConfig = Field(default_factory=ReportConfig)
    analysis: AnalysisConfig = Field(default_factory=AnalysisConfig)
