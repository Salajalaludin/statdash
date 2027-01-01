import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "./App";
import { Descriptive, safeCsvValue } from "./pages/Descriptive";
import { fmt } from "./components/ui";
import { Comparison, comparisonSentence } from "./pages/Comparison";
import { Correlation } from "./pages/Correlation";
import { Crosstab, crosstabSentence } from "./pages/Crosstab";
import { Normality } from "./pages/Normality";
import { Regression, regressionSentence } from "./pages/Regression";
import { Report } from "./pages/Report";

const profile = {
  sessionId: "00000000-0000-4000-8000-000000000000",
  expiresAt: "2099-01-01T00:00:00Z",
  filename: "sample.csv",
  rows: 2,
  columns: 1,
  missingCells: 0,
  duplicates: 0,
  memory: "1 KB",
  analyzedAt: "2026-01-01",
  parsingOptions: {},
  columnsProfile: [
    {
      name: "score",
      type: "Numeric continuous",
      valid: 2,
      missing: 0,
      missingPct: 0,
      unique: 2,
      uniquenessRatio: 1,
      invalidParse: 0,
      examples: ["1", "2"],
      warnings: [],
      mean: 1.5,
    },
  ],
  warnings: [],
  preview: [{ score: 1 }, { score: 2 }],
};
const analysis = {
  generatedAt: "2026-01-01",
  config: {
    selectedColumns: [],
    excludedColumns: [],
    significanceLevel: 0.05,
    correlationMethod: "pearson",
    normalitySampleLimit: 5000,
    randomSeed: 42,
    topCategories: 10,
    missingStrategy: "available_case",
  },
  profile,
  normality: [],
  correlation: {
    method: "pearson",
    columns: [],
    coefficients: [],
    p_values: [],
    sample_sizes: [],
    relationships: [],
    missing_strategy: "available_case",
    truncated: false,
    warning: "Exploratory.",
  },
  distributions: [
    {
      column: "score",
      valid_n: 2,
      histogram: [{ start: 1, end: 2, count: 2 }],
    },
  ],
  categoricalDistributions: [],
  datetimeDistributions: [],
  scatter: null,
  filterOptions: [
    {
      column: "score",
      type: "Numeric continuous",
      kind: "numeric",
      min: 1,
      max: 2,
    },
  ],
};
const ok = (data: unknown) => ({
  ok: true,
  status: 200,
  json: async () => ({
    success: true,
    requestId: "request",
    data,
  }),
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("StatDash error handling", () => {
  it("neutralizes spreadsheet formulas in CSV values", () => {
    expect(safeCsvValue('=WEBSERVICE("https://example.test")')).toBe(
      '\'=WEBSERVICE("https://example.test")',
    );
    expect(safeCsvValue("  @SUM(1,2)")).toBe("'  @SUM(1,2)");
    expect(safeCsvValue("ordinary text")).toBe("ordinary text");
  });

  it("shows the real API error instead of substituting demo statistics", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 422,
        json: async () => ({
          success: false,
          error: { message: "The uploaded file is corrupted." },
        }),
      }),
    );
    render(<App />);
    const input = document.querySelector(
      'input[type="file"]',
    ) as HTMLInputElement;
    fireEvent.change(input, {
      target: {
        files: [new File(["broken"], "broken.csv", { type: "text/csv" })],
      },
    });
    fireEvent.click(screen.getByRole("button", { name: /analyze dataset/i }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "The uploaded file is corrupted.",
    );
    expect(screen.queryByText("Analysis complete")).not.toBeInTheDocument();
  });

  it("offers the source code on the entry screen and the dashboard", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(ok(analysis)));
    render(<App />);
    const sourceLink = () => screen.getByRole("link", { name: "Source code" });
    expect(sourceLink()).toHaveAttribute(
      "href",
      "https://github.com/Salajalaludin/statdash",
    );
    fireEvent.click(screen.getByRole("button", { name: /try retail demo/i }));
    await screen.findByRole("button", { name: /report builder/i });
    expect(sourceLink()).toBeInTheDocument();
  });

  it("keeps the welcome screen when the demo API is unavailable", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new Error("API unavailable")),
    );
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: /try retail demo/i }));
    await waitFor(() =>
      expect(screen.getByRole("alert")).toHaveTextContent(
        "Can't reach the StatDash API",
      ),
    );
    expect(
      screen.getByRole("heading", { name: /open a dataset/i }),
    ).toBeInTheDocument();
  });

  it.each([
    [
      "a proxy 502 without an API body",
      () =>
        vi.fn().mockResolvedValue({
          ok: false,
          status: 502,
          json: async () => {
            throw new SyntaxError("Unexpected token '<'");
          },
        }),
    ],
    [
      "a network failure",
      () => vi.fn().mockRejectedValue(new TypeError("Failed to fetch")),
    ],
  ])("explains an unreachable API on %s", async (_case, makeFetch) => {
    vi.stubGlobal("fetch", makeFetch());
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: /try retail demo/i }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Can't reach the StatDash API. Check that the backend is running, then try again.",
    );
  });

  it("shows confidence intervals next to the descriptive estimates", () => {
    render(
      <Descriptive
        profile={profile as never}
        intervals={[
          {
            column: "score",
            n: 2,
            level: 0.95,
            mean: 1.5,
            meanLower: -4.85,
            meanUpper: 7.85,
            median: 1.5,
            medianLower: null,
            medianUpper: null,
          },
        ]}
      />,
    );
    expect(
      screen.getByRole("columnheader", { name: "Mean 95% CI" }),
    ).toBeVisible();
    expect(screen.getByText(`${fmt(-4.85)} to ${fmt(7.85)}`)).toBeVisible();
  });

  it("summarises a comparison in one quotable sentence", () => {
    const sentence = comparisonSentence({
      outcome: "score",
      group: "team",
      method: "welch_t",
      status: "ok",
      methodLabel: "Welch's t-test",
      statisticLabel: "t",
      df: [9.84],
      statistic: -2.5,
      pValue: 0.0004,
      n: 12,
      effect: { name: "Hedges' g", value: -1.3, magnitude: "large" },
      groups: [],
      droppedGroups: [],
      posthoc: [],
      warnings: [],
    });
    expect(sentence).toBe(
      `Welch's t-test: t(${fmt(9.84, 2)}) = ${fmt(-2.5, 3)}, p < 0.001; Hedges' g = ${fmt(-1.3, 2)} (large); n = 12.`,
    );
  });

  it("explains a comparison that could not run and lets the analyst remove it", () => {
    const onRerun = vi.fn();
    render(
      <Comparison
        analysis={
          {
            ...analysis,
            config: {
              ...analysis.config,
              comparisons: [
                { outcome: "score", group: "team", method: "auto" },
              ],
            },
            comparisons: [
              {
                outcome: "score",
                group: "team",
                method: "auto",
                status: "error",
                message: "team is not a column in this dataset.",
                groups: [],
                droppedGroups: [],
                posthoc: [],
                warnings: [],
              },
            ],
          } as never
        }
        onRerun={onRerun}
      />,
    );
    expect(
      screen.getByText("team is not a column in this dataset."),
    ).toBeVisible();
    fireEvent.click(
      screen.getByRole("button", { name: "Remove comparison score by team" }),
    );
    expect(onRerun.mock.calls[0][0].comparisons).toEqual([]);
  });

  it("shows cross-tabulation counts, row and column shares", () => {
    const table = {
      row: "team",
      column: "choice",
      status: "ok" as const,
      method: "chi_square",
      methodLabel: "Chi-square test of independence",
      selectionReason: "Chi-square test of independence.",
      statistic: 7.5,
      df: [1],
      pValue: 0.02,
      decision: "reject",
      n: 40,
      alpha: 0.05,
      rowLevels: ["a", "b"],
      columnLevels: ["x", "y"],
      counts: [
        [15, 5],
        [5, 15],
      ],
      expected: [
        [10, 10],
        [10, 10],
      ],
      residuals: [
        [3.16, -3.16],
        [-3.16, 3.16],
      ],
      rowTotals: [20, 20],
      columnTotals: [20, 20],
      effect: { name: "Cramér's V", value: 0.5, magnitude: "large" },
      warnings: [],
    };
    expect(crosstabSentence(table)).toBe(
      `Chi-square test of independence: χ²(1) = ${fmt(7.5, 3)}, p = ${(0.02).toLocaleString(undefined, { minimumFractionDigits: 3 })}; Cramér's V = ${fmt(0.5, 2)} (large); n = 40.`,
    );
    render(
      <Crosstab
        analysis={
          {
            ...analysis,
            config: {
              ...analysis.config,
              crosstabs: [{ row: "team", column: "choice" }],
            },
            crosstabs: [table],
          } as never
        }
        onRerun={vi.fn()}
      />,
    );
    expect(screen.getAllByText(`${fmt(75, 1)}%`)[0]).toBeVisible();
    fireEvent.click(screen.getByRole("button", { name: "Counts" }));
    expect(screen.getAllByText("15")[0]).toBeVisible();
    expect(screen.getByText("Associated at α = 0.05")).toBeVisible();
  });

  it("fits a model from the chosen outcome and predictors", () => {
    const onRerun = vi.fn();
    const twoNumeric = {
      ...analysis,
      profile: {
        ...profile,
        columnsProfile: [
          ...profile.columnsProfile,
          { ...profile.columnsProfile[0], name: "hours" },
        ],
      },
    };
    render(<Regression analysis={twoNumeric as never} onRerun={onRerun} />);
    fireEvent.click(screen.getByRole("checkbox", { name: "hours" }));
    fireEvent.click(screen.getByRole("button", { name: /fit model/i }));
    expect(onRerun.mock.calls[0][0].regressions).toEqual([
      { outcome: "score", predictors: ["hours"] },
    ]);
    expect(
      regressionSentence({
        outcome: "score",
        predictors: ["hours"],
        status: "ok",
        rSquared: 0.5,
        adjRSquared: 0.45,
        fStatistic: 9,
        df: [1, 9],
        pValue: 0.015,
        residualSE: 1.2,
        n: 11,
        terms: [],
        references: {},
        residualPoints: [],
        warnings: [],
      }),
    ).toBe(
      `Linear regression of score: R² = ${fmt(0.5, 3)}, adjusted R² = ${fmt(0.45, 3)}, F(1, 9) = ${fmt(9, 3)}, p = ${(0.015).toLocaleString(undefined, { minimumFractionDigits: 3 })}; residual SE = ${fmt(1.2)}; n = 11.`,
    );
  });

  it("requests the reproducible script and explains when there is none", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: false,
      status: 422,
      json: async () => ({
        success: false,
        error: { message: "The demo dataset is generated in memory." },
      }),
    });
    vi.stubGlobal("fetch", fetchMock);
    render(<Report analysis={analysis as never} />);
    fireEvent.click(screen.getByRole("button", { name: /r script/i }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "The demo dataset is generated in memory.",
    );
    expect(fetchMock.mock.calls[0][0]).toBe(
      "/api/v1/sessions/00000000-0000-4000-8000-000000000000/script?language=r",
    );
  });

  it("exposes the upload control with an accessible name", () => {
    render(<App />);
    expect(
      screen.getByRole("button", { name: /choose a csv or excel dataset/i }),
    ).toBeVisible();
  });

  it("deletes a temporary session when import review is cancelled", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(ok(profile))
      .mockResolvedValueOnce(ok({ deleted: true }));
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);
    const input = document.querySelector(
      'input[type="file"]',
    ) as HTMLInputElement;
    fireEvent.change(input, {
      target: {
        files: [new File(["score\n1"], "sample.csv", { type: "text/csv" })],
      },
    });
    fireEvent.click(screen.getByRole("button", { name: /analyze dataset/i }));
    await screen.findByRole("heading", { name: /review import and schema/i });
    fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
    await waitFor(() =>
      expect(fetchMock).toHaveBeenLastCalledWith(
        "/api/v1/sessions/00000000-0000-4000-8000-000000000000",
        { method: "DELETE" },
      ),
    );
    expect(
      await screen.findByRole("heading", { name: /open a dataset/i }),
    ).toBeVisible();
  });

  it("sends row filters with the analysis settings", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(ok(analysis))
      .mockResolvedValueOnce(ok(analysis));
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: /try retail demo/i }));
    await screen.findByText("Analysis complete");
    fireEvent.click(screen.getByRole("button", { name: /analysis settings/i }));
    fireEvent.click(screen.getByRole("button", { name: /add condition/i }));
    fireEvent.change(screen.getByLabelText("Filter 1 condition"), {
      target: { value: "gte" },
    });
    fireEvent.change(screen.getByLabelText("Filter 1 value"), {
      target: { value: "2" },
    });
    fireEvent.click(screen.getByRole("button", { name: /apply and rerun/i }));
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(2));
    const body = JSON.parse(
      String((fetchMock.mock.calls[1][1] as RequestInit).body),
    );
    expect(body.filters).toEqual([
      { column: "score", operator: "gte", value: "2", values: [] },
    ]);
  });

  it("never shows a tiny p-value as zero", () => {
    const tiny = {
      ...analysis,
      correlation: {
        ...analysis.correlation,
        columns: ["a", "b"],
        coefficients: [
          [1, 0.143],
          [0.143, 1],
        ],
        p_values: [
          [0, 0],
          [0, 0],
        ],
        sample_sizes: [
          [9, 9],
          [9, 9],
        ],
        relationships: [
          { left: "a", right: "b", coefficient: 0.143, p_value: 0, n: 9 },
          { left: "a", right: "c", coefficient: 0.013, p_value: 0.14081, n: 9 },
        ],
      },
      normality: [
        {
          column: "a",
          eligible: true,
          valid_n: 9,
          tested_n: 9,
          statistic: 0.5,
          p_value: 0,
          alpha: 0.05,
          decision: "reject",
        },
      ],
    };
    const { container } = render(
      <Correlation analysis={tiny as never} onRerun={vi.fn()} />,
    );
    expect(container).toHaveTextContent(/r = 0[.,]143 · p < 0\.001 · n = 9/);
    expect(container).toHaveTextContent(/r = 0[.,]013 · p = 0[.,]141 · n = 9/);
    expect(
      screen.getAllByTitle(/^a × b: r = 0[.,]143, p < 0\.001, n = 9$/),
    ).toHaveLength(1);
    cleanup();
    render(<Normality analysis={tiny as never} />);
    expect(screen.getByText("< 0.001")).toBeInTheDocument();
  });

  it("applies edited analysis settings through the canonical analysis endpoint", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(ok(analysis))
      .mockResolvedValueOnce(ok(analysis));
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: /try retail demo/i }));
    await screen.findByText("Analysis complete");
    fireEvent.click(screen.getByRole("button", { name: /analysis settings/i }));
    fireEvent.change(screen.getByLabelText("Significance level"), {
      target: { value: "0.01" },
    });
    fireEvent.click(screen.getByRole("button", { name: /apply and rerun/i }));
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(2));
    const request = fetchMock.mock.calls[1][1] as RequestInit;
    expect(JSON.parse(String(request.body)).significanceLevel).toBe(0.01);
  });
});
