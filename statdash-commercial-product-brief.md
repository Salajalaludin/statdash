# Product Development & Commercialization Brief  
## Statistical Dashboard Starter Kit

> **Working product name:** StatDash  
> **Marketplace title:** **StatDash — React & FastAPI Statistical Dashboard Starter Kit**  
> **Product type:** Commercial source-code starter kit / boilerplate  
> **Primary channels:** Gumroad and CodeCanyon  
> **Document status:** Product specification for MVP development and commercial release  
> **Target language:** English-first product, UI, code comments, and documentation  
> **Target release:** Version `1.0.0`

---

## 1. Executive Summary

**StatDash** is a production-oriented starter kit for developers who need to build a statistical analysis dashboard without creating the ingestion pipeline, statistical engine, visualization layer, report generator, and project structure from zero.

The buyer receives a complete full-stack codebase built with **React + TypeScript** and **FastAPI**, including:

- CSV and Excel ingestion;
- automatic column-type detection;
- data-quality profiling;
- descriptive statistics;
- normality and correlation analysis;
- automatic statistical visualizations;
- PDF and DOCX report export;
- modular backend services;
- reusable frontend components;
- sample datasets;
- automated tests;
- Docker and local development setup;
- buyer-facing documentation;
- a deployable live demo.

### Core value proposition

> **Build and deliver a statistical dashboard in days instead of spending one to two weeks on project setup, data profiling, statistical utilities, chart orchestration, report export, and documentation.**

StatDash is not positioned as a finished no-code analytics SaaS. It is a **developer product** designed to be cloned, rebranded, configured, extended, and integrated into client or internal projects.

---

## 2. Product Vision

Create a commercial starter kit that is:

1. **Useful immediately**  
   A buyer can install the project, upload a dataset, and generate a report without modifying the source code.

2. **Easy to extend**  
   Statistical tests, charts, report sections, and data-source adapters can be added without changing the core architecture.

3. **Statistically responsible**  
   Results include sample sizes, missing-data handling, assumptions, warnings, and interpretation notes rather than displaying isolated p-values.

4. **Commercially reusable**  
   The codebase is clean, documented, configurable, rebrandable, and suitable for freelance, agency, or internal development work.

5. **Marketplace-ready**  
   The package includes installation documentation, licensed assets, screenshots, a live demo, changelog, versioning, and clear support boundaries.

---

## 3. Product Objectives

### 3.1 Business objectives

- Produce a reusable digital product that can be sold repeatedly.
- Establish a portfolio asset demonstrating statistical engineering and full-stack development.
- Create a base product that can later generate:
  - paid add-ons;
  - higher-priced agency licenses;
  - custom implementation services;
  - niche versions for research, quality control, education, or business analytics.

### 3.2 Product objectives

- Reduce initial statistical dashboard development time by at least several working days.
- Let a new buyer reach the first successful analysis within **15 minutes after installation**.
- Let a buyer understand the codebase architecture without needing direct support.
- Keep the MVP focused enough to remain stable and supportable.

### 3.3 Success indicators

| Area | Target for v1.0 |
|---|---|
| Installation | Fresh installation succeeds using documented steps |
| Time to first result | Dataset uploaded and analyzed within 15 minutes after setup |
| Demo stability | No critical errors across supported demo files |
| Test quality | Core statistical functions and upload validation are covered |
| Documentation | Installation, configuration, extension, deployment, and troubleshooting are documented |
| Buyer experience | No undocumented mandatory dependency or hidden setup step |
| Performance envelope | Reliable on reference datasets within the documented limits |
| Marketplace readiness | Source package, documentation, preview assets, demo, changelog, and license notes are complete |

---

## 4. Target Market

### 4.1 Primary buyer personas

#### A. Freelance web or data developer

**Situation:** Frequently receives projects requiring CSV upload, descriptive statistics, charts, and downloadable reports.

**Pain points:**

- repeats the same setup work for every client;
- has limited time for statistical implementation;
- needs a presentable base that can be rebranded quickly;
- wants a working backend and frontend instead of disconnected snippets.

**Buying reason:** Save implementation time and reduce delivery risk.

---

#### B. Small software or analytics agency

**Situation:** Builds dashboards or internal tools for multiple clients.

**Pain points:**

- inconsistent project structure between developers;
- repeated creation of upload, profiling, and report modules;
- expensive onboarding for junior developers;
- needs code that can become an internal foundation.

**Buying reason:** Standardize delivery and reuse a maintainable codebase.

---

#### C. Developer building an internal research tool

**Situation:** Needs a private dashboard for analysts, researchers, quality teams, or operations staff.

**Pain points:**

- off-the-shelf BI tools do not provide the required statistical workflow;
- cannot upload sensitive datasets to an external SaaS;
- needs full control over deployment and source code.

**Buying reason:** Self-hosted starting point with transparent statistical logic.

---

#### D. Technical student or junior developer

**Situation:** Wants to learn how a full-stack analytical application is structured.

**Pain points:**

- tutorials are fragmented;
- academic projects are often monolithic;
- examples rarely include validation, testing, deployment, or documentation.

**Buying reason:** Study a complete implementation and use it as a portfolio foundation.

---

### 4.2 Secondary buyers

- university laboratories;
- independent consultants;
- survey and market-research teams;
- quality-control teams;
- education technology developers;
- open-data portal developers.

### 4.3 Explicitly not the primary target

- nontechnical users expecting a hosted SaaS with accounts and permanent storage;
- organizations requiring terabyte-scale analytics;
- buyers seeking advanced predictive modeling out of the box;
- users requiring regulated clinical, legal, or financial decision support.

---

## 5. Jobs to Be Done

A buyer should be able to say:

> “When I receive a dashboard project involving tabular data, I want a clean statistical foundation that already handles upload, profiling, analysis, visualization, and export, so I can focus on the client-specific workflow.”

Supporting jobs:

- quickly create a client proof of concept;
- deploy an internal analytics tool;
- reuse statistical components in another application;
- demonstrate full-stack statistical engineering;
- add domain-specific analysis without rewriting the foundation;
- white-label the dashboard for a client.

---

## 6. Product Positioning

### 6.1 Positioning statement

For developers and small agencies building data-analysis applications, **StatDash** is a full-stack statistical dashboard starter kit that provides a modular analysis engine, automatic visualizations, report export, and commercial-quality documentation.

Unlike generic admin templates or academic notebooks, StatDash combines:

- working statistical logic;
- a real API;
- a polished analytical workflow;
- reusable source code;
- error handling;
- tests;
- deployment configuration;
- buyer documentation.

### 6.2 Market category

- Developer tool
- Full-stack starter kit
- Statistical dashboard boilerplate
- Data-analysis source-code template
- Self-hosted analytical application foundation

### 6.3 Product promise

**Upload data, inspect quality, run responsible descriptive analysis, visualize results, and export a report—through code designed to be extended.**

---

## 7. Scope Definition

## 7.1 Included in MVP

1. CSV and Excel file upload.
2. File and schema validation.
3. Data preview.
4. Automatic semantic type inference.
5. Manual column-type override.
6. Data-quality summary.
7. Descriptive statistics by variable type.
8. Outlier diagnostics.
9. Normality analysis.
10. Pearson and Spearman correlation.
11. Automatic and user-selected charts.
12. Analysis configuration.
13. PDF report export.
14. DOCX report export.
15. Temporary session-based file handling.
16. Sample datasets and demo mode.
17. Responsive dashboard interface.
18. Light and dark themes.
19. Developer documentation.
20. Buyer installation documentation.
21. Docker and local development setup.
22. Core automated tests.

## 7.2 Explicit non-goals for v1.0

The following must not be silently added during MVP development:

- user registration and authentication;
- subscriptions or payment processing;
- permanent cloud storage;
- team collaboration;
- real-time multiuser editing;
- database connectors;
- automated data cleaning that changes uploaded values;
- regression modeling;
- ANOVA or MANOVA;
- time-series forecasting;
- clustering;
- machine-learning pipelines;
- drag-and-drop dashboard builders;
- datasets above the documented reference limit;
- background job queues;
- multi-tenant SaaS architecture;
- AI-generated statistical conclusions.

These can become separate add-ons or later major versions.

---

## 8. Functional Requirements

## 8.1 Landing and demo experience

The public demo should provide:

- concise explanation of the product;
- “Try Demo Dataset” action;
- “Upload Dataset” action;
- supported file formats;
- privacy note;
- product feature summary;
- link to documentation;
- clear indication that uploaded demo data is temporary.

The marketplace demo must not require buyer credentials.

---

## 8.2 File ingestion

### Supported formats

- `.csv`
- `.xlsx`
- `.xls` only when the selected parsing dependency supports it reliably

### CSV configuration

- delimiter auto-detection;
- encoding detection with safe fallback;
- configurable decimal separator;
- configurable thousands separator;
- header-row selection;
- optional missing-value tokens;
- preview before full analysis.

### Excel configuration

- sheet selection;
- header-row selection;
- preview before full analysis;
- merged-cell warning where detectable;
- formula-cell handling documented clearly.

### Upload validation

The backend must validate:

- extension;
- MIME type where available;
- file signature where practical;
- configurable maximum file size;
- configurable row limit;
- configurable column limit;
- empty files;
- files containing no valid table;
- duplicate column names;
- unsupported workbook structures;
- parser errors;
- password-protected files;
- suspicious compressed-file behavior.

### Reference limits

Default production-safe configuration for v1.0:

| Limit | Default |
|---|---:|
| Maximum upload size | 25 MB |
| Maximum rows | 100,000 |
| Maximum columns | 150 |
| Preview rows | 100 |
| Temporary session lifetime | 30 minutes |
| Maximum scatter-matrix variables | 5 |

All limits must be configurable through environment variables.

---

## 8.3 Dataset overview

After ingestion, show:

- source filename;
- selected sheet where applicable;
- row count;
- column count;
- duplicate-row count;
- total missing-cell count;
- memory estimate;
- inferred column types;
- analysis timestamp;
- active parsing options;
- warnings detected during ingestion.

---

## 8.4 Column-type inference

The engine should classify columns into:

- numeric continuous;
- numeric discrete;
- categorical;
- boolean;
- datetime;
- identifier;
- free text;
- unsupported or mixed.

### Inference principles

- Do not classify every integer column as continuous.
- Detect high-cardinality identifiers.
- Detect numeric-looking strings.
- Detect datetime-looking strings using a configurable confidence threshold.
- Preserve the original data.
- Allow the user to override inferred types before analysis.
- Record the final type mapping in the exported report.

---

## 8.5 Data-quality profiling

### Dataset-level diagnostics

- duplicate rows;
- entirely empty rows;
- entirely empty columns;
- constant columns;
- near-constant columns;
- duplicate column names;
- mixed-type columns;
- infinite numeric values;
- suspicious identifier columns;
- high-cardinality categorical variables.

### Column-level diagnostics

- nonmissing count;
- missing count;
- missing percentage;
- unique count;
- uniqueness ratio;
- detected type;
- minimum and maximum where relevant;
- invalid parse count;
- example values;
- warning labels.

### Missingness

- missing-value bar chart;
- missing-value table;
- optional missingness matrix for manageable column counts;
- no automatic imputation in v1.0;
- report must state the missing-value strategy used by each analysis.

---

## 8.6 Descriptive statistics

### Numeric variables

Include:

- valid count;
- missing count;
- mean;
- median;
- standard deviation;
- variance;
- minimum;
- first quartile;
- third quartile;
- maximum;
- range;
- interquartile range;
- skewness;
- excess kurtosis;
- coefficient of variation when mathematically appropriate;
- lower and upper IQR outlier fences;
- outlier count and percentage.

### Categorical and boolean variables

Include:

- valid count;
- missing count;
- unique categories;
- mode;
- mode frequency;
- mode percentage;
- top categories;
- frequency table;
- rare-category warning;
- high-cardinality warning.

### Datetime variables

Include:

- valid count;
- missing count;
- earliest timestamp;
- latest timestamp;
- time span;
- unique timestamp count;
- inferred granularity where practical;
- invalid datetime count.

### Identifier and text variables

Include limited profiling only:

- valid count;
- missing count;
- unique count;
- uniqueness ratio;
- minimum, median, and maximum text length;
- duplicate-value count;
- identifier warning.

Statistical summaries that are not meaningful for identifiers or free text must not be displayed.

---

## 8.7 Outlier diagnostics

v1.0 should provide exploratory outlier detection using the IQR rule:

- lower fence: `Q1 - 1.5 × IQR`;
- upper fence: `Q3 + 1.5 × IQR`;
- outlier count;
- outlier percentage;
- lower-tail and upper-tail counts;
- boxplot annotation.

Important behavior:

- never delete or modify outliers automatically;
- label the method as an exploratory rule, not proof of invalid data;
- suppress the calculation when IQR is zero or data are insufficient;
- include a warning for highly discrete variables.

---

## 8.8 Normality analysis

### Required output

For each eligible numeric variable:

- valid sample size;
- test used;
- test statistic;
- p-value;
- configured significance level;
- decision label;
- Q-Q plot;
- histogram with density representation;
- warnings and interpretation notes.

### Default strategy

- require at least three valid observations;
- use Shapiro–Wilk only within the configured test range;
- when the dataset exceeds the configured limit, use a reproducible sample and disclose the sample size;
- always pair the test with visual diagnostics;
- warn that large samples can detect trivial deviations from normality;
- avoid the wording “the data are normal”;
- use wording such as “insufficient evidence to reject normality at α = 0.05.”

### Configuration

- significance level;
- random seed;
- maximum test sample;
- selected columns;
- missing-data handling.

---

## 8.9 Correlation analysis

### Supported methods

- Pearson correlation;
- Spearman rank correlation.

### Required output

- correlation coefficient;
- pairwise valid sample size;
- p-value;
- missing-data strategy;
- heatmap;
- strongest positive relationships;
- strongest negative relationships;
- optional scatterplot for a selected pair.

### Statistical safeguards

- exclude nonnumeric and identifier columns by default;
- handle constant variables gracefully;
- show sample size because pairwise missingness may differ;
- label p-values as exploratory;
- state that correlation does not imply causation;
- do not assign causal interpretations;
- allow the buyer to replace the strength-label thresholds through configuration.

---

## 8.10 Visualization engine

### Automatic charts

| Variable or analysis | Default visualization |
|---|---|
| Numeric | Histogram |
| Numeric | Boxplot |
| Numeric normality | Q-Q plot |
| Categorical | Horizontal frequency bar chart |
| Boolean | Frequency bar chart |
| Datetime | Count over time when granularity is valid |
| Missingness | Missing-value bar chart |
| Correlation | Heatmap |
| Two numeric variables | Scatterplot |
| Selected numeric subset | Scatter matrix |

### Chart behavior

- render only charts meaningful for the selected variable type;
- lazy-load expensive charts;
- cap automatic category counts;
- group remaining low-frequency categories into “Other” only for visualization;
- preserve complete frequency tables in analysis output;
- include loading, empty, and error states;
- provide PNG or SVG download where supported;
- support light and dark themes;
- remain readable on common laptop resolutions.

---

## 8.11 Analysis configuration panel

The user can configure:

- selected columns;
- excluded columns;
- semantic type overrides;
- significance level;
- correlation method;
- normality sample limit;
- random seed;
- number of top categories;
- missing-data strategy;
- report title;
- report subtitle;
- organization name;
- optional report logo;
- included report sections.

Configuration should be serializable as JSON.

---

## 8.12 Report export

### Export formats

- PDF
- DOCX

### Required report sections

1. Cover page.
2. Dataset metadata.
3. Analysis configuration.
4. Data-quality summary.
5. Column-type summary.
6. Descriptive statistics.
7. Missing-value report.
8. Outlier diagnostics.
9. Normality results.
10. Correlation results.
11. Selected charts.
12. Warnings and limitations.
13. Statistical disclaimer.
14. Generation timestamp.
15. Application version.

### Export principles

- exported values must match dashboard values;
- report generation must use the same analysis result object;
- tables must paginate cleanly;
- charts must be legible;
- long column names must wrap;
- empty analyses must be omitted or clearly marked;
- the report must not claim that automated findings replace expert judgment;
- report branding must be configurable.

---

## 8.13 Session handling

v1.0 will use temporary, anonymous analysis sessions.

Each session should have:

- server-generated UUID;
- sanitized file metadata;
- parsing configuration;
- inferred schema;
- final schema overrides;
- analysis result cache;
- creation timestamp;
- expiry timestamp.

Default behavior:

- no permanent database;
- files stored only in a temporary directory;
- automatic deletion after expiration;
- manual “Delete Session” action;
- session data inaccessible without the session token;
- deployment documentation must explain storage limitations on ephemeral hosting.

---

## 9. Statistical Responsibility Standard

The product must differentiate itself through transparent and cautious statistical output.

Every statistical module should expose:

- method name;
- input columns;
- valid sample size;
- excluded observations;
- missing-data handling;
- parameter settings;
- assumptions;
- warnings;
- test statistic where applicable;
- p-value where applicable;
- effect or association measure;
- human-readable interpretation template;
- machine-readable result.

### Prohibited behavior

- presenting p-values without sample size;
- declaring causation from correlation;
- claiming proof of normality;
- automatically removing outliers;
- applying numeric tests to identifiers;
- hiding failed assumptions;
- silently sampling data;
- changing uploaded data without an explicit action;
- generating domain conclusions not supported by the analysis.

---

## 10. User Experience

## 10.1 Primary workflow

1. Open dashboard.
2. Upload a dataset or use a demo dataset.
3. Configure parsing options.
4. Review the data preview.
5. Confirm or override detected column types.
6. Review dataset quality warnings.
7. Open descriptive statistics.
8. Inspect charts and diagnostics.
9. Configure normality and correlation analysis.
10. Select report sections.
11. Add optional branding.
12. Export PDF or DOCX.
13. Delete the temporary session.

## 10.2 Main screens

### A. Welcome / upload screen

- product introduction;
- drag-and-drop area;
- format and size guidance;
- demo dataset selector;
- privacy note.

### B. Import configuration

- file metadata;
- CSV delimiter and encoding;
- Excel sheet selector;
- header selection;
- preview table;
- validation messages.

### C. Schema review

- detected type;
- confidence or warning;
- sample values;
- user override;
- exclude toggle.

### D. Dashboard overview

- key dataset metrics;
- quality score or diagnostic summary;
- warning cards;
- type distribution;
- missingness overview.

A “quality score” must not be presented as scientifically objective unless its formula is fully documented. Prefer a warning count and severity summary in v1.0.

### E. Analysis workspace

Recommended tabs:

- Overview
- Data Quality
- Descriptive Statistics
- Distributions
- Normality
- Correlation
- Report

### F. Report builder

- report metadata;
- organization branding;
- section toggles;
- preview outline;
- export buttons.

---

## 11. UI and Design Direction

### 11.1 Visual character

- professional;
- analytical;
- clean;
- premium but neutral;
- suitable for rebranding;
- not visually tied to a university or academic assignment.

### 11.2 Layout principles

- desktop-first analytical workspace;
- responsive down to tablet width;
- persistent project sidebar;
- clear analysis hierarchy;
- compact tables;
- sticky table headers;
- consistent empty and error states;
- progressive disclosure for advanced settings.

### 11.3 Design system

Recommended:

- React;
- TypeScript;
- Vite;
- Tailwind CSS;
- accessible headless UI components;
- Lucide icons or another redistribution-compatible icon set;
- Plotly.js for statistical charts;
- TanStack Query for server state;
- React Hook Form and schema validation for forms.

All included third-party assets and dependencies require a commercial redistribution license audit before release.

### 11.4 Accessibility

Minimum requirements:

- keyboard-accessible controls;
- visible focus states;
- semantic labels;
- chart data available in tables;
- sufficient contrast;
- errors not communicated by color alone;
- reduced-motion support where practical.

---

## 12. Technical Architecture

## 12.1 Recommended stack

| Layer | Technology |
|---|---|
| Frontend | React + TypeScript + Vite |
| Styling | Tailwind CSS |
| API client | TanStack Query |
| Forms | React Hook Form + schema validation |
| Charts | Plotly.js |
| Backend API | FastAPI |
| Validation | Pydantic |
| Data processing | pandas + NumPy |
| Statistical tests | SciPy |
| Excel parsing | openpyxl |
| PDF export | ReportLab |
| DOCX export | python-docx |
| Backend tests | pytest |
| Frontend tests | Vitest + Testing Library |
| End-to-end smoke tests | Playwright or equivalent |
| Code quality | Ruff, mypy, ESLint, Prettier |
| Containerization | Docker + Docker Compose |
| API documentation | OpenAPI / Swagger |
| Deployment demo | Static frontend host + persistent Python web service |

Version numbers should be locked to tested releases before packaging. Do not advertise compatibility with untested versions.

---

## 12.2 Architectural principles

- separation between ingestion, profiling, analysis, visualization payloads, and reporting;
- pure statistical functions where possible;
- typed API contracts;
- reusable result schemas;
- no analysis logic inside route handlers;
- no direct report calculations separate from the analysis engine;
- dependency injection for storage and configuration;
- adapters for future file formats and report renderers;
- centralized error taxonomy;
- environment-based configuration;
- deterministic tests.

---

## 12.3 Backend modules

```text
backend/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── health.py
│   │   │   ├── uploads.py
│   │   │   ├── sessions.py
│   │   │   ├── profiling.py
│   │   │   ├── analyses.py
│   │   │   └── reports.py
│   │   └── dependencies.py
│   ├── core/
│   │   ├── config.py
│   │   ├── errors.py
│   │   ├── logging.py
│   │   └── security.py
│   ├── ingestion/
│   │   ├── base.py
│   │   ├── csv_reader.py
│   │   ├── excel_reader.py
│   │   ├── validation.py
│   │   └── type_inference.py
│   ├── profiling/
│   │   ├── dataset_profile.py
│   │   ├── numeric_profile.py
│   │   ├── categorical_profile.py
│   │   ├── datetime_profile.py
│   │   └── quality_rules.py
│   ├── statistics/
│   │   ├── descriptive.py
│   │   ├── outliers.py
│   │   ├── normality.py
│   │   ├── correlation.py
│   │   └── interpretation.py
│   ├── reports/
│   │   ├── base.py
│   │   ├── pdf_renderer.py
│   │   ├── docx_renderer.py
│   │   └── templates/
│   ├── schemas/
│   │   ├── uploads.py
│   │   ├── datasets.py
│   │   ├── analyses.py
│   │   ├── reports.py
│   │   └── errors.py
│   ├── storage/
│   │   ├── base.py
│   │   ├── local_temp.py
│   │   └── cleanup.py
│   └── main.py
├── tests/
├── scripts/
├── pyproject.toml
├── .env.example
└── Dockerfile
```

---

## 12.4 Frontend modules

```text
frontend/
├── src/
│   ├── app/
│   │   ├── router.tsx
│   │   ├── providers.tsx
│   │   └── config.ts
│   ├── api/
│   │   ├── client.ts
│   │   ├── uploads.ts
│   │   ├── sessions.ts
│   │   ├── analyses.ts
│   │   └── reports.ts
│   ├── components/
│   │   ├── charts/
│   │   ├── data-table/
│   │   ├── feedback/
│   │   ├── forms/
│   │   ├── layout/
│   │   └── ui/
│   ├── features/
│   │   ├── upload/
│   │   ├── import-config/
│   │   ├── schema-review/
│   │   ├── overview/
│   │   ├── data-quality/
│   │   ├── descriptive/
│   │   ├── normality/
│   │   ├── correlation/
│   │   └── report-builder/
│   ├── hooks/
│   ├── lib/
│   ├── types/
│   ├── styles/
│   └── main.tsx
├── tests/
├── public/
├── package.json
├── .env.example
└── Dockerfile
```

---

## 12.5 Repository structure

```text
statdash/
├── frontend/
├── backend/
├── docs/
├── demo-data/
├── preview-assets/
├── scripts/
│   ├── setup.sh
│   ├── setup.ps1
│   ├── start-dev.sh
│   └── start-dev.ps1
├── docker-compose.yml
├── README.md
├── CHANGELOG.md
├── SECURITY.md
├── SUPPORT.md
├── THIRD_PARTY_LICENSES.md
└── LICENSE-NOTICE.md
```

Do not include:

- `node_modules`;
- virtual environments;
- build caches;
- local environment secrets;
- uploaded buyer data;
- private API keys;
- editor-specific files that are not needed;
- internal marketplace credentials;
- unlicensed preview assets.

---

## 13. API Outline

The exact API may change during implementation, but the buyer-facing structure should remain predictable.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1/health` | Service health |
| `POST` | `/api/v1/uploads/preview` | Validate file and return import preview |
| `POST` | `/api/v1/sessions` | Create analysis session |
| `GET` | `/api/v1/sessions/{id}` | Read session metadata |
| `DELETE` | `/api/v1/sessions/{id}` | Delete session and temporary files |
| `PUT` | `/api/v1/sessions/{id}/schema` | Save type overrides |
| `POST` | `/api/v1/sessions/{id}/profile` | Generate dataset profile |
| `POST` | `/api/v1/sessions/{id}/normality` | Run normality analysis |
| `POST` | `/api/v1/sessions/{id}/correlation` | Run correlation analysis |
| `POST` | `/api/v1/sessions/{id}/reports/pdf` | Generate PDF |
| `POST` | `/api/v1/sessions/{id}/reports/docx` | Generate DOCX |

### API response rules

Every response should include:

- request or correlation ID;
- success state;
- typed payload;
- structured warnings;
- predictable error code;
- user-safe message;
- optional developer detail in development mode.

Do not return raw Python stack traces in production.

---

## 14. Error Handling

### Error categories

- invalid file;
- unsupported format;
- parsing failure;
- limit exceeded;
- empty dataset;
- invalid configuration;
- insufficient observations;
- unsupported analysis;
- expired session;
- report-generation failure;
- internal service error.

### UX requirements

Every error state must tell the user:

1. what failed;
2. the likely reason;
3. what can be changed;
4. whether uploaded data were retained or deleted;
5. how to find the troubleshooting guide.

---

## 15. Security and Privacy

## 15.1 Default privacy model

- no account required;
- no permanent storage;
- no analytics tracking on uploaded content;
- temporary files deleted automatically;
- file contents excluded from application logs;
- report files deleted with their session;
- sample data clearly separated from user data.

## 15.2 Upload hardening

- sanitize filenames;
- generate server-side storage names;
- never execute uploaded content;
- validate archive expansion behavior;
- prevent path traversal;
- reject password-protected or unreadable workbooks;
- enforce upload, row, and column limits;
- rate-limit public demo uploads;
- use restricted temporary directories;
- set request timeouts;
- clean orphan sessions at startup and on schedule.

## 15.3 Deployment guidance

Documentation must cover:

- allowed CORS origins;
- HTTPS;
- reverse-proxy upload limits;
- environment secrets;
- temporary disk behavior;
- public demo rate limiting;
- process memory limits;
- disabling debug mode;
- backup expectations;
- privacy-policy customization.

## 15.4 Security documentation

Include:

- `SECURITY.md`;
- supported-version policy;
- vulnerability-reporting contact;
- dependency update procedure;
- disclosure that the starter kit is not certified for regulated data.

---

## 16. Performance Requirements

### Reference environment

Document a reproducible reference environment before release, including:

- operating system;
- Python version;
- Node version;
- CPU;
- RAM;
- browser;
- sample file size;
- row and column count.

### Minimum performance expectations

- preview should not parse the entire workbook when avoidable;
- large tables should use pagination or virtualization;
- chart rendering should be lazy;
- analysis endpoints should expose progress states in the UI even when processing is synchronous;
- repeated report export should reuse cached analysis results;
- correlation analysis must warn or restrict excessively wide numeric matrices;
- memory errors must return a safe message rather than crash the service.

Do not publish performance claims until benchmarked on the release candidate.

---

## 17. Testing Strategy

## 17.1 Backend unit tests

Cover:

- CSV parsing;
- Excel sheet selection;
- type inference;
- duplicate-column handling;
- numeric statistics;
- categorical statistics;
- datetime profiling;
- missing-value counts;
- IQR outlier detection;
- normality test configuration;
- Pearson correlation;
- Spearman correlation;
- constant-column handling;
- insufficient sample handling;
- report value consistency;
- temporary-file cleanup.

Use deterministic fixtures and known expected values.

## 17.2 API integration tests

Cover:

- valid upload;
- invalid extension;
- corrupted file;
- file-size limit;
- empty dataset;
- session creation;
- schema override;
- analysis requests;
- expired session;
- report download;
- session deletion.

## 17.3 Frontend tests

Cover:

- upload interactions;
- parsing configuration;
- schema override;
- loading state;
- validation errors;
- empty analysis state;
- table rendering;
- report configuration;
- theme behavior.

## 17.4 End-to-end smoke test

Minimum release smoke flow:

1. start frontend and backend;
2. load demo dataset;
3. inspect preview;
4. confirm schema;
5. generate profile;
6. open normality tab;
7. open correlation tab;
8. export PDF;
9. export DOCX;
10. delete session.

## 17.5 Statistical verification

For core functions:

- compare results with trusted SciPy, NumPy, or pandas outputs;
- include hand-verifiable small datasets;
- test missing values;
- test ties;
- test constant vectors;
- test extreme values;
- record numerical tolerance.

---

## 18. Demo Data

Include at least three redistribution-safe datasets created specifically for the product or sourced under compatible terms.

### Dataset A — Retail performance

Purpose:

- mixed numeric, categorical, boolean, and datetime columns;
- missing values;
- skewed revenue;
- multiple stores and product categories.

### Dataset B — Manufacturing quality

Purpose:

- continuous measurements;
- outliers;
- batch categories;
- pass/fail variable;
- correlation between selected process variables.

### Dataset C — Survey responses

Purpose:

- ordinal numeric values;
- categorical variables;
- missing responses;
- high-cardinality free-text field;
- identifier column.

Each dataset must include:

- data dictionary;
- license or provenance;
- intended demo scenarios;
- known expected warnings;
- expected statistical results for regression testing.

Do not include confidential, scraped, or ambiguously licensed datasets.

---

## 19. Documentation Package

## 19.1 Buyer documentation

Required documents:

- Quick Start;
- Installation Guide;
- Configuration Reference;
- User Guide;
- Architecture Guide;
- API Guide;
- Customization Guide;
- Rebranding Guide;
- Adding a Statistical Module;
- Adding a Chart;
- Adding a Report Section;
- Deployment Guide;
- Troubleshooting;
- FAQ;
- Support Policy;
- Changelog;
- Third-Party License Notice.

## 19.2 Documentation quality standard

Documentation must:

- be written in clear English;
- assume the buyer may be a junior developer;
- include commands for Windows, macOS, and Linux where they differ;
- explain expected command output;
- include screenshots;
- list supported versions;
- disclose known limitations;
- distinguish local development from production deployment;
- avoid undocumented manual fixes.

## 19.3 CodeCanyon documentation format

Prepare:

- public online documentation;
- packaged HTML documentation;
- optional PDF documentation;
- concise installation, customization, and usage instructions;
- third-party asset credits.

The marketplace documentation and the bundled documentation must describe the same release.

---

## 20. Installation Experience

### Supported setup paths

#### A. Docker setup

```bash
docker compose up --build
```

Expected result:

- frontend available;
- API available;
- health check succeeds;
- demo dataset loads.

#### B. Manual setup

Backend:

```bash
cd backend
python -m venv .venv
# Activate the environment for the operating system
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Release documentation must use the actual tested package manager and dependency files. Do not document both npm and pnpm unless both are tested.

### Setup helpers

Include:

- `setup.sh`;
- `setup.ps1`;
- `start-dev.sh`;
- `start-dev.ps1`;
- `.env.example`;
- environment-variable reference;
- health-check command.

---

## 21. Commercial Package Structure

## 21.1 Gumroad package

```text
statdash-v1.0.0-gumroad.zip
├── Source/
│   ├── frontend/
│   ├── backend/
│   ├── scripts/
│   └── docker-compose.yml
├── Documentation/
│   ├── index.html
│   ├── quick-start.pdf
│   └── screenshots/
├── Demo-Data/
├── Licensing/
│   ├── license.txt
│   └── third-party-licenses.txt
├── CHANGELOG.txt
└── README-FIRST.txt
```

## 21.2 CodeCanyon package

```text
statdash-v1.0.0-codecanyon.zip
├── Main-Files/
│   ├── frontend/
│   ├── backend/
│   ├── scripts/
│   ├── demo-data/
│   ├── docker-compose.yml
│   ├── README.md
│   └── CHANGELOG.md
├── Documentation/
│   ├── index.html
│   └── assets/
└── Licensing/
    └── third-party-licenses.txt
```

### Packaging rules

- source and documentation must be organized, not dumped into the ZIP root;
- no secrets or private configuration;
- no unnecessary generated files;
- no dependency folders;
- no asset without redistribution rights;
- package version must match documentation and changelog;
- installation must be retested from the final ZIP, not only from the development repository.

---

## 22. Licensing Strategy

## 22.1 Gumroad

Recommended commercial tiers:

### Solo / Single Project License

- use in one end product for the buyer or one named client, but not both;
- modification allowed;
- development, staging, backup, and production instances for the same product count as one product;
- permanent client handoff transfers the project license and prohibits reuse by the original buyer;
- resale of the starter kit itself prohibited;
- redistribution of source as a competing template prohibited.

### Agency / Multi-Project License

- use only for the positive project allowance written in the Purchase Record;
- modification and white-labeling allowed;
- each client implementation or white-label copy consumes one project;
- redistribution as a standalone starter kit prohibited;
- source may be delivered only as part of a licensed client end product.

Direct and Gumroad checkout must link the exact license version, require affirmative acceptance, and preserve the acceptance record. The seller's legal address and legal notice email must appear in the Purchase Record. Qualified Indonesian counsel should review the final seller identity, consumer terms, and checkout implementation.

## 22.2 CodeCanyon

Use the platform's applicable Regular or Extended License exclusively. Do not combine it with the direct agreement or advertise the direct Agency allowance as included. Build the dedicated CodeCanyon archive so its root notice points to the buyer's Envato Purchase Record.

## 22.3 Dependency licensing

For every source release:

- inventory all direct and bundled dependencies;
- lock and record the complete resolved dependency graph and license metadata;
- verify commercial use;
- verify redistribution rights;
- preserve required notices;
- replace any incompatible asset;
- document preview-only assets separately;
- regenerate artifact-specific notices if compiled assets, installed packages, wheels, or container images are distributed.

---

## 23. Support and Maintenance

## 23.1 Included support

Support should cover:

- installation issues on supported environments;
- confirmed bugs;
- missing documented files;
- clarification of documented configuration;
- marketplace package defects.

## 23.2 Excluded support

Support does not include:

- custom feature development;
- deployment to every hosting provider;
- modification of buyer code;
- statistical consulting;
- analysis of buyer datasets;
- integration with undocumented systems;
- errors caused by unsupported dependency upgrades.

## 23.3 Support process

- require order verification where the platform supports it;
- use a support email or ticket form;
- publish required diagnostic information;
- never ask buyers to send confidential datasets;
- provide a reproducible minimal-data template;
- maintain an FAQ from recurring issues.

## 23.4 Update policy

Recommended:

- semantic versioning;
- changelog for every release;
- critical security fixes for the current major version;
- migration notes for breaking changes;
- no promise of lifetime feature updates;
- compatibility matrix for Python, Node, and browsers.

---

## 24. Marketplace Presentation

## 24.1 Proposed listing title

**StatDash — React & FastAPI Statistical Dashboard Starter Kit**

Alternative:

**StatDash — CSV & Excel Statistical Analysis Dashboard Boilerplate**

Avoid titles containing unsupported superlatives such as “best,” “ultimate,” or “complete AI platform.”

## 24.2 One-line listing pitch

> Launch a self-hosted statistical analysis dashboard with CSV/Excel upload, data profiling, descriptive statistics, assumption checks, interactive charts, and PDF/DOCX reports.

## 24.3 Recommended feature bullets

- React + TypeScript frontend
- FastAPI statistical backend
- CSV and Excel import
- Smart column-type detection
- Data-quality profiling
- Numeric and categorical summaries
- Missing-value diagnostics
- IQR outlier analysis
- Shapiro–Wilk workflow with Q-Q plots
- Pearson and Spearman correlation
- Interactive statistical charts
- PDF and DOCX reports
- Temporary privacy-oriented sessions
- Docker and manual setup
- Sample datasets
- Automated tests
- Developer-friendly modular architecture
- English documentation
- Rebrand-ready interface

## 24.4 Suggested search keywords

- statistical dashboard;
- data analysis dashboard;
- CSV analyzer;
- Excel analyzer;
- descriptive statistics;
- React dashboard;
- FastAPI;
- pandas;
- data profiling;
- correlation heatmap;
- report generator;
- analytics boilerplate;
- developer starter kit;
- self-hosted analytics.

Use only the number and format of tags permitted by the selected marketplace.

## 24.5 Preview assets

Prepare at minimum:

1. dashboard overview;
2. upload and import configuration;
3. schema review;
4. data-quality report;
5. descriptive statistics;
6. distribution charts;
7. normality analysis;
8. correlation heatmap;
9. report builder;
10. PDF or DOCX preview;
11. architecture overview;
12. responsive interface.

For CodeCanyon, prepare a clean 3:2 cover image and multiple high-resolution preview images. The cover should show the actual interface rather than a text-heavy advertisement.

## 24.6 Demo requirements

The live demo should:

- be fully functional;
- load quickly;
- use demo data by default;
- support buyer file upload within strict limits;
- automatically delete uploads;
- display a privacy notice;
- be tested inside an iframe;
- avoid third-party cookies where possible;
- contain no purchase popups inside the embedded preview;
- provide a reset-demo action.

---

## 25. Pricing Hypothesis

Pricing must be validated against live comparable products immediately before launch.

### Recommended initial test

| Channel / Tier | Initial hypothesis |
|---|---:|
| Gumroad launch price | USD 29–39 |
| Gumroad standard Solo price | USD 49 |
| Gumroad Agency price | USD 99–149 |
| CodeCanyon Regular License | Test around USD 39–49 |
| CodeCanyon Extended License | Set according to marketplace positioning and current comparable items |

### Pricing principles

- do not compete as the cheapest source-code template;
- justify price with documentation, tests, statistical rigor, and report export;
- use a limited launch discount rather than a permanently low list price;
- raise price after meaningful feature and documentation improvements;
- avoid promising unlimited support in low-priced tiers.

---

## 26. Go-to-Market Sequence

### Phase 1 — Private beta

Target:

- three to five developers;
- one junior developer;
- one buyer unfamiliar with the project.

Validate:

- setup instructions;
- time to first analysis;
- confusing terminology;
- report quality;
- extension workflow;
- Windows installation;
- missing documentation.

### Phase 2 — Gumroad soft launch

Reasons:

- faster iteration;
- flexible license tiers;
- direct buyer feedback;
- easier delivery of updates.

Goals:

- obtain first paid users;
- identify installation friction;
- collect testimonials;
- stabilize documentation;
- validate pricing.

### Phase 3 — CodeCanyon submission

Submit only after:

- final ZIP passes fresh-install tests;
- public documentation is live;
- preview assets are complete;
- demo is reliable;
- licenses are audited;
- common beta issues are resolved;
- metadata and listing copy are finalized.

### Phase 4 — Content marketing

Create:

- short demo video;
- architecture article;
- “build a statistical dashboard” tutorial;
- comparison with notebook-only workflows;
- sample client customization;
- launch thread or LinkedIn post;
- portfolio case study.

---

## 27. Development Plan

A five-week build plus release buffer is more realistic than treating documentation and marketplace packaging as last-day tasks.

## Week 1 — Architecture and ingestion

- finalize product scope;
- scaffold frontend and backend;
- establish typed API contracts;
- implement CSV and Excel preview;
- implement upload validation;
- implement session storage;
- create initial UI shell;
- add test fixtures.

**Exit criteria:** A supported file can be uploaded, previewed, validated, and deleted.

## Week 2 — Profiling engine

- semantic type inference;
- schema override;
- dataset profile;
- numeric profile;
- categorical profile;
- datetime profile;
- missingness diagnostics;
- quality warnings;
- backend unit tests.

**Exit criteria:** Profile results are deterministic, tested, and exposed through the API.

## Week 3 — Statistical analysis and charts

- descriptive statistics UI;
- outlier diagnostics;
- normality workflow;
- Pearson and Spearman analysis;
- heatmap;
- histograms;
- boxplots;
- Q-Q plots;
- scatterplot;
- chart downloads.

**Exit criteria:** All v1.0 analysis modules work with the three demo datasets.

## Week 4 — Reports and commercial UX

- report builder;
- PDF export;
- DOCX export;
- configurable branding;
- light and dark themes;
- polished loading and error states;
- responsive cleanup;
- first end-to-end test.

**Exit criteria:** Dashboard and exported reports show consistent values.

## Week 5 — Documentation, QA, and packaging

- Docker setup;
- PowerShell and shell scripts;
- buyer documentation;
- public documentation;
- test final ZIP;
- dependency and license audit;
- security review;
- demo deployment;
- marketplace screenshots;
- listing copy;
- changelog;
- support policy.

**Exit criteria:** A new tester can install from the packaged ZIP without developer assistance.

## Release buffer

Use the buffer only for:

- beta defects;
- platform review changes;
- documentation gaps;
- deployment issues;
- packaging corrections.

Do not use the release buffer to add new feature categories.

---

## 28. Acceptance Criteria for v1.0

The MVP is ready only when all statements below are true.

### Installation

- [ ] Docker installation works from the final package.
- [ ] Manual Windows installation works from the final package.
- [ ] Manual macOS or Linux installation works from the final package.
- [ ] `.env.example` contains every required variable.
- [ ] No undocumented service is required.

### Upload and ingestion

- [ ] Valid CSV files can be previewed and analyzed.
- [ ] Valid Excel sheets can be selected and analyzed.
- [ ] Corrupted and unsupported files return clear errors.
- [ ] File, row, and column limits are enforced.
- [ ] Duplicate column names are handled predictably.
- [ ] Temporary files are deleted on session expiry.

### Statistical engine

- [ ] Numeric summaries match expected fixtures.
- [ ] Categorical summaries match expected fixtures.
- [ ] Missing values are reported consistently.
- [ ] Identifier columns are excluded from unsuitable analyses.
- [ ] Outlier calculations are tested.
- [ ] Normality analysis discloses sampling.
- [ ] Correlation includes pairwise sample size.
- [ ] Constant and insufficient-data cases do not crash.

### UI

- [ ] Every API request has loading, success, empty, and error states.
- [ ] Tables remain usable with long column names.
- [ ] Charts are readable in both themes.
- [ ] Keyboard navigation works for primary actions.
- [ ] Demo reset works.

### Reports

- [ ] PDF export succeeds with all demo datasets.
- [ ] DOCX export succeeds with all demo datasets.
- [ ] Dashboard and report values match.
- [ ] Empty sections are handled cleanly.
- [ ] Report warnings and limitations are present.

### Commercial package

- [ ] README is complete.
- [ ] English HTML documentation is included.
- [ ] Public documentation is deployed.
- [ ] Demo is deployed and tested in an iframe.
- [ ] Preview images are complete.
- [ ] Third-party licenses are documented.
- [ ] Final package contains no secrets.
- [ ] Version numbers match across code, package, docs, and changelog.
- [ ] Final ZIP has passed a clean-machine installation test.

---

## 29. Risk Register

| Risk | Impact | Mitigation |
|---|---|---|
| Scope expands into a full analytics platform | Release delay and unstable product | Lock non-goals and move additions to v1.1 or add-ons |
| Statistical output is oversimplified | Loss of buyer trust | Include assumptions, sample sizes, warnings, and visual diagnostics |
| Large files exhaust memory | Demo or buyer deployment crashes | Enforce documented limits and provide configuration guidance |
| Excel parsing produces edge cases | Support burden | Support a documented subset and provide explicit errors |
| Export values differ from dashboard | Critical credibility issue | Generate both from one canonical analysis result |
| Windows setup is difficult | Refund and support risk | Test PowerShell setup and document exact versions |
| Buyer expects a hosted SaaS | Negative reviews | Clearly state that the product is source code and self-hosted |
| Unlicensed asset is included | Legal and marketplace rejection risk | Complete a dependency and asset license audit |
| Demo upload creates privacy concerns | Buyer distrust | Use temporary sessions, auto-delete, limits, and clear disclosure |
| Documentation is delayed | Rejection and refunds | Build documentation throughout development |
| Live preview breaks inside iframe | Lower conversion | Test iframe behavior and avoid fragile cookie-dependent flows |
| Product is priced too low | High support burden with weak margin | Sell on implementation quality, not price alone |
| Product is too generic | Weak differentiation | Emphasize statistical responsibility, modularity, and export workflow |
| CodeCanyon review rejects presentation | Launch delay | Follow current technical, metadata, documentation, and preview requirements |
| Dependency update breaks setup | Support burden | Lock tested versions and publish a compatibility matrix |

---

## 30. Post-MVP Roadmap

### v1.1 — Workflow improvements

- saved local analysis configuration;
- branded report themes;
- more import controls;
- grouped summaries;
- additional chart customization;
- enhanced data-quality rules;
- downloadable analysis JSON;
- improved accessibility.

### v1.2 — Statistical add-on

Potential paid add-on:

- one-sample and two-sample tests;
- chi-square test;
- one-way ANOVA;
- nonparametric alternatives;
- effect sizes;
- confidence intervals;
- multiple-comparison adjustments.

### v2.0 — Application foundation

- authentication;
- database persistence;
- project history;
- background processing;
- object storage;
- team workspaces;
- role-based access;
- deployment presets.

### Separate commercial add-ons

- Regression Analysis Pack
- Survey Analysis Pack
- Quality Control / SPC Pack
- Time Series Pack
- White-Label Agency Pack
- Database Connector Pack
- AI Explanation Pack with strict guardrails

Each add-on should reuse the same result schema and module interface.

---

## 31. Definition of Done

StatDash v1.0 is complete when it is not merely “working on the developer’s machine,” but can be:

- installed from the commercial ZIP;
- understood by a buyer;
- tested with included data;
- safely demonstrated online;
- extended without rewriting the core;
- supported without repeatedly explaining undocumented setup;
- submitted to CodeCanyon with compliant documentation and presentation;
- sold on Gumroad with a clear license and value proposition.

The release should feel like a maintained developer product—not a repackaged academic project.

---

## 32. Immediate Next Actions

- [ ] Confirm final product name and check brand availability.
- [ ] Freeze the v1.0 feature list and non-goals.
- [ ] Decide the tested Python and Node versions.
- [ ] Scaffold the repository structure.
- [ ] Define Pydantic schemas before building the dashboard UI.
- [ ] Create the three synthetic demo datasets.
- [ ] Write expected statistical outputs for test fixtures.
- [ ] Build CSV and Excel preview first.
- [ ] Start documentation alongside implementation.
- [ ] Create a dependency and asset license inventory.
- [ ] Prepare a clean Windows test environment.
- [ ] Build the Gumroad beta package before the CodeCanyon package.
- [ ] Validate marketplace pricing immediately before launch.
- [ ] Test the final ZIP on a clean machine.
