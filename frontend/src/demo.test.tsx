import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { afterAll, afterEach, beforeAll, expect, it, vi } from "vitest";
import type { ComponentType } from "react";

const analysis = (method: string) => ({
  generatedAt: "2026-01-01",
  config: {
    selectedColumns: [],
    excludedColumns: [],
    significanceLevel: 0.05,
    correlationMethod: method,
    normalitySampleLimit: 5000,
    randomSeed: 42,
    topCategories: 10,
    missingStrategy: "available_case",
  },
  profile: {
    sessionId: "00000000-0000-4000-8000-000000000000",
    // Long expired: a static demo must not show a session countdown.
    expiresAt: "2020-01-01T00:00:00Z",
    filename: "retail_performance.csv",
    rows: 2,
    columns: 1,
    missingCells: 0,
    duplicates: 0,
    memory: "1 KB",
    analyzedAt: "2026-01-01",
    parsingOptions: {},
    columnsProfile: [],
    warnings: [],
    preview: [],
  },
  normality: [],
  correlation: {
    method,
    columns: [],
    coefficients: [],
    p_values: [],
    sample_sizes: [],
    relationships: [],
    missing_strategy: "available_case",
    truncated: false,
    warning: "Exploratory.",
  },
  distributions: [],
  categoricalDistributions: [],
  datetimeDistributions: [],
  scatter: null,
});

let App: ComponentType;
beforeAll(async () => {
  vi.stubEnv("MODE", "demo");
  vi.resetModules();
  App = (await import("./App")).default;
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
afterAll(() => vi.unstubAllEnvs());

it("opens on precomputed results and only ever requests demo files", async () => {
  const fetchMock = vi.fn(async (url: string) => ({
    ok: true,
    json: async () =>
      analysis(url.includes("spearman") ? "spearman" : "pearson"),
  }));
  vi.stubGlobal("fetch", fetchMock);
  render(<App />);
  await screen.findByText("Analysis complete");
  expect(screen.getByText(/read-only demo/i)).toBeInTheDocument();
  expect(screen.queryByText(/session/i)).not.toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "New analysis" })).toBeNull();
  expect(screen.getByRole("link", { name: "Run it yourself" })).toHaveAttribute(
    "href",
    expect.stringContaining("#quick-start"),
  );

  fireEvent.click(screen.getByRole("button", { name: "Correlation" }));
  fireEvent.click(screen.getByRole("button", { name: "Spearman" }));
  await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(2));
  await waitFor(() => expect(screen.queryByRole("status")).toBeNull());
  for (const [url] of fetchMock.mock.calls)
    expect(url).toMatch(/demo\/(pearson|spearman)\/analysis\.json$/);

  // Downloads follow the method shown on screen.
  fireEvent.click(screen.getByRole("button", { name: "Report builder" }));
  fireEvent.click(screen.getByRole("button", { name: "Export PDF" }));
  await waitFor(() =>
    expect(fetchMock.mock.lastCall?.[0]).toMatch(
      /demo\/spearman\/statdash-report\.pdf$/,
    ),
  );
});

it("locks the controls that need the API", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => ({ ok: true, json: async () => analysis("pearson") })),
  );
  render(<App />);
  await screen.findByText("Analysis complete");
  for (const [tab, control] of [
    ["Schema review", "Apply schema"],
    ["Analysis settings", "Apply and rerun"],
  ]) {
    fireEvent.click(screen.getByRole("button", { name: tab }));
    expect(screen.getByRole("button", { name: control })).toBeDisabled();
    expect(screen.getByText(/locked in the demo/i)).toBeInTheDocument();
  }
  fireEvent.click(screen.getByRole("button", { name: "Report builder" }));
  expect(screen.getByLabelText("Report title")).toBeDisabled();
  expect(screen.getByRole("button", { name: "Export PDF" })).toBeEnabled();
});

it("offers a retry when the demo data cannot load", async () => {
  const fetchMock = vi
    .fn()
    .mockRejectedValueOnce(new TypeError("offline"))
    .mockResolvedValueOnce({ ok: true, json: async () => analysis("pearson") });
  vi.stubGlobal("fetch", fetchMock);
  render(<App />);
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Couldn't load the demo file",
  );
  fireEvent.click(screen.getByRole("button", { name: "Try again" }));
  expect(await screen.findByText("Analysis complete")).toBeInTheDocument();
});
