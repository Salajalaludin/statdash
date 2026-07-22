import { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BookOpen,
  Database,
  Download,
  FileChartColumn,
  FileSpreadsheet,
  FlaskConical,
  LayoutDashboard,
  LoaderCircle,
  Menu,
  Moon,
  MoreHorizontal,
  PanelLeftClose,
  Plus,
  Settings2,
  ShieldCheck,
  SlidersHorizontal,
  Sun,
  Table2,
} from "lucide-react";
import type { AnalysisConfig, AnalysisResult } from "../types";
import { API, jsonRequest } from "../lib/api";
import { Brand } from "./ui";
import { Overview } from "../pages/Overview";
import { Schema } from "../pages/Schema";
import { AnalysisSettings } from "../pages/AnalysisSettings";
import { Quality } from "../pages/Quality";
import { Descriptive } from "../pages/Descriptive";
import { Distribution } from "../pages/Distribution";
import { Normality } from "../pages/Normality";
import { Correlation } from "../pages/Correlation";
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
  const [dark, setDark] = useState(false);
  const [sidebar, setSidebar] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const remainingMinutes = () =>
    Math.max(
      0,
      Math.ceil((Date.parse(initial.profile.expiresAt) - Date.now()) / 60000),
    );
  const [minutes, setMinutes] = useState(remainingMinutes);
  const profile = analysis.profile;
  useEffect(() => {
    const timer = setInterval(() => setMinutes(remainingMinutes()), 60000);
    return () => clearInterval(timer);
  }, []);
  const rerun = async (config: AnalysisConfig = analysis.config) => {
    setBusy(true);
    setError("");
    try {
      setAnalysis(
        await jsonRequest(`/api/v1/sessions/${profile.sessionId}/analysis`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(config),
        }),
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
    <div className={`app ${dark ? "dark" : ""} ${sidebar ? "" : "collapsed"}`}>
      <aside>
        <div className="side-top">
          <Brand />
          <button
            aria-label="Collapse sidebar"
            onClick={() => setSidebar(false)}
          >
            <PanelLeftClose size={18} />
          </button>
        </div>
        <button className="new-analysis" onClick={close}>
          <Plus size={17} /> New analysis
        </button>
        <div className="side-label">ANALYSIS</div>
        <nav>
          {nav.map(([label, Icon]) => (
            <button
              key={label}
              className={tab === label ? "active" : ""}
              onClick={() => setTab(label)}
            >
              <Icon size={17} />
              <span>{label}</span>
              {label === "Data quality" && (
                <i>
                  {
                    profile.warnings.filter(
                      (w) =>
                        w.severity === "warning" || w.severity === "critical",
                    ).length
                  }
                </i>
              )}
            </button>
          ))}
        </nav>
        <div className="side-label">DATASET</div>
        <div className="dataset-chip">
          <div>
            <FileSpreadsheet size={17} />
          </div>
          <span>
            <b>{profile.filename}</b>
            <small>
              {profile.rows.toLocaleString()} rows · {profile.columns} columns
            </small>
          </span>
          <MoreHorizontal size={17} />
        </div>
        <div className="side-bottom">
          <a
            className="side-link"
            href={`${API}/docs`}
            target="_blank"
            rel="noreferrer"
          >
            <BookOpen size={17} />
            Documentation
          </a>
          <div className="privacy-chip">
            <ShieldCheck size={16} />
            <span>
              <b>Temporary session</b>
              <small>Expires in about {minutes} minutes</small>
            </span>
          </div>
        </div>
      </aside>
      <section className="workspace">
        <header className="topbar">
          <button
            className="mobile-menu"
            aria-label="Open navigation"
            onClick={() => setSidebar(true)}
          >
            <Menu size={19} />
          </button>
          <div className="crumb">
            <Database size={16} />
            <span>{profile.filename}</span>
            <b>/</b>
            <strong>{tab}</strong>
          </div>
          <div className="top-actions">
            <button aria-label="Toggle theme" onClick={() => setDark(!dark)}>
              {dark ? <Sun size={18} /> : <Moon size={18} />}
            </button>
            <button className="export" onClick={() => setTab("Report builder")}>
              <Download size={16} /> Export report
            </button>
          </div>
        </header>
        <main className="content">
          {error && (
            <div className="error-banner" role="alert">
              <AlertTriangle size={17} />
              {error}
            </div>
          )}
          {busy && (
            <div className="loading-line" role="status">
              <LoaderCircle className="spin" /> Updating analysis…
            </div>
          )}
          {tab === "Overview" && (
            <Overview
              analysis={analysis}
              onTab={setTab}
              onRerun={() => rerun()}
            />
          )}{" "}
          {tab === "Schema review" && (
            <Schema
              profile={profile}
              config={analysis.config}
              onUpdated={(result) => {
                setAnalysis(result);
                setTab("Overview");
              }}
            />
          )}{" "}
          {tab === "Analysis settings" && (
            <AnalysisSettings analysis={analysis} onApply={rerun} />
          )}{" "}
          {tab === "Data quality" && <Quality profile={profile} />}{" "}
          {tab === "Descriptive" && <Descriptive profile={profile} />}{" "}
          {tab === "Distributions" && <Distribution analysis={analysis} />}{" "}
          {tab === "Normality" && (
            <Normality analysis={analysis} onRerun={rerun} />
          )}{" "}
          {tab === "Correlation" && (
            <Correlation analysis={analysis} onRerun={rerun} />
          )}{" "}
          {tab === "Report builder" && <Report analysis={analysis} />}{" "}
        </main>
      </section>
    </div>
  );
}
