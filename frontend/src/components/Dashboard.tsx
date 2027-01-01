import { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BookOpen,
  ChartSpline,
  Download,
  FileChartColumn,
  FlaskConical,
  Grid3x3,
  LayoutDashboard,
  LoaderCircle,
  Menu,
  Scale,
  Settings2,
  ShieldCheck,
  SlidersHorizontal,
  Table2,
  X,
} from "lucide-react";
import type { AnalysisConfig, AnalysisResult } from "../types";
import { API, jsonRequest } from "../lib/api";
import { DEMO, RUN_URL, demoAnalysis } from "../lib/demo";
import { DemoLock } from "./DemoLock";
import { Band, KeyPanel } from "./ui";
import { Overview } from "../pages/Overview";
import { Schema } from "../pages/Schema";
import { AnalysisSettings } from "../pages/AnalysisSettings";
import { Quality } from "../pages/Quality";
import { Descriptive } from "../pages/Descriptive";
import { Distribution } from "../pages/Distribution";
import { Normality } from "../pages/Normality";
import { Correlation } from "../pages/Correlation";
import { Comparison } from "../pages/Comparison";
import { Crosstab } from "../pages/Crosstab";
import { Regression } from "../pages/Regression";
import { Report } from "../pages/Report";

const nav = [
  ["Overview", LayoutDashboard],
  ["Schema review", SlidersHorizontal],
  ["Analysis settings", Settings2],
  ["Data quality", ShieldCheck],
  ["Descriptive", Table2],
  ["Distributions", BarChart3],
  ["Normality", FlaskConical],
  ["Correlation", Activity],
  ["Group comparison", Scale],
  ["Cross-tabulation", Grid3x3],
  ["Regression", ChartSpline],
  ["Report builder", FileChartColumn],
] as const;

export function Dashboard({
  initial,
  onClose,
}: {
  initial: AnalysisResult;
  onClose: () => void;
}) {
  const [analysis, setAnalysis] = useState(initial);
  const [tab, setTab] = useState("Overview");
  const [navOpen, setNavOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const remainingMinutes = () =>
    Math.max(
      0,
      Math.ceil((Date.parse(initial.profile.expiresAt) - Date.now()) / 60000),
    );
  const [minutes, setMinutes] = useState(remainingMinutes);
  const profile = analysis.profile;
  const flagged = profile.warnings.filter(
    (w) => w.severity === "warning" || w.severity === "critical",
  ).length;
  useEffect(() => {
    const timer = setInterval(() => setMinutes(remainingMinutes()), 60000);
    return () => clearInterval(timer);
  }, []);
  const go = (next: string) => {
    setTab(next);
    setNavOpen(false);
  };
  const rerun = async (config: AnalysisConfig = analysis.config) => {
    setBusy(true);
    setError("");
    try {
      setAnalysis(
        DEMO
          ? await demoAnalysis(config.correlationMethod)
          : await jsonRequest(
              `/api/v1/sessions/${profile.sessionId}/analysis`,
              {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(config),
              },
            ),
      );
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  };
  const close = async () => {
    try {
      await jsonRequest(`/api/v1/sessions/${profile.sessionId}`, {
        method: "DELETE",
      });
    } catch {
      /* session may already be expired */
    }
    onClose();
  };
  return (
    <div className={`shell app${navOpen ? " nav-open" : ""}`}>
      <Band
        sheet="Sheet"
        lead={
          <button
            className="band-icon nav-toggle"
            aria-label={navOpen ? "Close navigation" : "Open navigation"}
            aria-expanded={navOpen}
            onClick={() => setNavOpen(!navOpen)}
          >
            {navOpen ? <X size={18} /> : <Menu size={18} />}
          </button>
        }
        actions={
          <>
            <button
              className="btn band-btn quiet"
              onClick={() => go("Report builder")}
            >
              <Download size={15} aria-hidden="true" />
              <span>Export report</span>
            </button>
            <span className="band-gap" aria-hidden="true" />
            {DEMO ? (
              <a
                className="btn band-btn"
                href={RUN_URL}
                target="_blank"
                rel="noreferrer"
              >
                Run it yourself
              </a>
            ) : (
              <button className="btn band-btn" onClick={close}>
                New analysis
              </button>
            )}
          </>
        }
      >
        <b title={profile.filename}>{profile.filename}</b>
        <span className="band-muted">
          {analysis.filter
            ? `${profile.rows.toLocaleString()} of ${analysis.filter.rowsBefore.toLocaleString()} rows (filtered)`
            : `${profile.rows.toLocaleString()} rows`}{" "}
          · {profile.columns} columns
        </span>
        {DEMO ? (
          <span className="band-clock">Read-only demo, synthetic data</span>
        ) : (
          <span
            className={`band-clock${minutes <= 5 ? " soon" : ""}`}
            aria-live="polite"
          >
            {minutes > 0
              ? `Session ends in ${minutes} min`
              : "Session expired — start a new analysis"}
          </span>
        )}
      </Band>
      <nav className="rail" aria-label="Analysis">
        <p className="rail-label">Analysis</p>
        {nav.map(([label, Icon]) => (
          <button
            key={label}
            className={tab === label ? "active" : ""}
            aria-current={tab === label ? "page" : undefined}
            onClick={() => go(label)}
          >
            <Icon size={16} aria-hidden="true" />
            <span>{label}</span>
            {label === "Data quality" && flagged > 0 && (
              <i aria-label={`${flagged} warnings`}>{flagged}</i>
            )}
          </button>
        ))}
        {!DEMO && (
          <a
            className="rail-link"
            href={`${API}/docs`}
            target="_blank"
            rel="noreferrer"
          >
            <BookOpen size={16} aria-hidden="true" />
            API documentation
          </a>
        )}
      </nav>
      <main className="content">
        {error && (
          <div className="error-banner" role="alert">
            <AlertTriangle size={17} aria-hidden="true" />
            {error}
          </div>
        )}
        {busy && (
          <div className="loading-line" role="status">
            <LoaderCircle className="spin" size={16} aria-hidden="true" />
            Updating analysis…
          </div>
        )}
        {tab === "Overview" && <Overview analysis={analysis} onTab={go} />}
        {tab === "Schema review" && (
          <DemoLock>
            <Schema
              profile={profile}
              config={analysis.config}
              onUpdated={(result) => {
                setAnalysis(result);
                setTab("Overview");
              }}
            />
          </DemoLock>
        )}
        {tab === "Analysis settings" && (
          <DemoLock>
            <AnalysisSettings analysis={analysis} onApply={rerun} />
          </DemoLock>
        )}
        {tab === "Data quality" && (
          <Quality
            profile={profile}
            excluded={analysis.config.excludedColumns}
          />
        )}
        {tab === "Descriptive" && (
          <Descriptive
            profile={profile}
            excluded={analysis.config.excludedColumns}
            intervals={analysis.intervals ?? []}
          />
        )}
        {tab === "Distributions" && <Distribution analysis={analysis} />}
        {tab === "Normality" && <Normality analysis={analysis} />}
        {tab === "Correlation" && (
          <Correlation analysis={analysis} onRerun={rerun} />
        )}
        {tab === "Group comparison" && (
          <Comparison analysis={analysis} onRerun={rerun} />
        )}
        {tab === "Cross-tabulation" && (
          <Crosstab analysis={analysis} onRerun={rerun} />
        )}
        {tab === "Regression" && (
          <Regression analysis={analysis} onRerun={rerun} />
        )}
        {tab === "Report builder" && <Report analysis={analysis} />}
      </main>
      <KeyPanel
        columns={profile.columnsProfile}
        excluded={analysis.config.excludedColumns}
        config={analysis.config}
        filter={analysis.filter}
        filterOptions={analysis.filterOptions}
      />
    </div>
  );
}
