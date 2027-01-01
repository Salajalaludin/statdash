import { useState } from "react";
import { FileCode, FileText, LoaderCircle, ShieldCheck } from "lucide-react";
import type { AnalysisResult } from "../types";
import { downloadFile } from "../components/charts";
import { apiFetch, failureMessage } from "../lib/api";
import { DEMO, demoFetch, demoUrl } from "../lib/demo";
import { DemoLock } from "../components/DemoLock";
import { CardHead, PageTitle } from "../components/ui";

const choices = [
  ["metadata", "Dataset metadata"],
  ["quality", "Data-quality summary"],
  ["types", "Column-type summary"],
  ["descriptive", "Descriptive statistics"],
  ["missingness", "Missing-value report"],
  ["outliers", "Outlier diagnostics"],
  ["normality", "Normality results"],
  ["correlation", "Correlation results"],
  ["comparisons", "Group comparisons"],
  ["crosstabs", "Cross-tabulations"],
  ["regressions", "Linear regression"],
  ["charts", "Selected charts"],
  ["limitations", "Warnings & limitations"],
];

export function Report({ analysis }: { analysis: AnalysisResult }) {
  const [title, setTitle] = useState(
    `${analysis.profile.filename} — Statistical Profile`,
  );
  const [organization, setOrganization] = useState("");
  const [subtitle, setSubtitle] = useState(
    "Exploratory data quality and statistical analysis",
  );
  const [logo, setLogo] = useState<string | null>(null);
  const [sections, setSections] = useState(() => choices.map(([key]) => key));
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const method = analysis.config.correlationMethod;
  const chooseLogo = (file?: File) => {
    if (!file) {
      setLogo(null);
      return;
    }
    if (
      !["image/png", "image/jpeg"].includes(file.type) ||
      file.size > 1_000_000
    ) {
      setError("Logo must be a PNG or JPEG no larger than 1 MB.");
      return;
    }
    const reader = new FileReader();
    reader.onload = () => setLogo(String(reader.result));
    reader.readAsDataURL(file);
  };
  const downloadScript = async (language: "python" | "r") => {
    setBusy(language);
    setError("");
    try {
      const filename =
        language === "python" ? "statdash_analysis.py" : "statdash_analysis.R";
      const response = DEMO
        ? await demoFetch(`${method}/${filename}`)
        : await apiFetch(
            `/api/v1/sessions/${analysis.profile.sessionId}/script?language=${language}`,
          );
      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(
          failureMessage(response.status, body, "Script export failed."),
        );
      }
      downloadFile(filename, await response.text(), "text/plain");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy("");
    }
  };
  const download = async (kind: "pdf" | "docx") => {
    setBusy(kind);
    setError("");
    try {
      const response = DEMO
        ? await demoFetch(`${method}/statdash-report.${kind}`)
        : await apiFetch(
            `/api/v1/sessions/${analysis.profile.sessionId}/reports/${kind}`,
            {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                report: {
                  title,
                  subtitle,
                  organization,
                  logoDataUrl: logo,
                  includedSections: sections,
                },
              }),
            },
          );
      if (!response.ok) {
        const body = await response.json().catch(() => null);
        throw new Error(
          failureMessage(response.status, body, "Report generation failed."),
        );
      }
      downloadFile(`statdash-report.${kind}`, await response.blob());
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy("");
    }
  };
  return (
    <>
      <PageTitle
        title="Report builder"
        desc="Exports the latest canonical analysis result."
      />
      {error && (
        <div className="error-banner" role="alert">
          {error}
        </div>
      )}
      <div className="report-grid">
        <div className="report-column">
          <DemoLock>
            <section className="panel report-form">
              <CardHead
                title="Report details"
                sub="Applied to both PDF and DOCX"
              />
              <label>
                Report title
                <input
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                />
              </label>
              <label>
                Organization
                <input
                  value={organization}
                  onChange={(e) => setOrganization(e.target.value)}
                  placeholder="Optional"
                />
              </label>
              <label>
                Subtitle
                <input
                  value={subtitle}
                  onChange={(e) => setSubtitle(e.target.value)}
                />
              </label>
              <label>
                Logo (optional PNG/JPEG, max 1 MB)
                <input
                  aria-label="Report logo"
                  type="file"
                  accept="image/png,image/jpeg"
                  onChange={(e) => chooseLogo(e.target.files?.[0])}
                />
              </label>
              <fieldset className="section-picks">
                <legend>Included sections</legend>
                {choices.map(([key, label]) => (
                  <label className="check" key={key}>
                    <input
                      type="checkbox"
                      checked={sections.includes(key)}
                      onChange={(e) =>
                        setSections(
                          e.target.checked
                            ? [...sections, key]
                            : sections.filter((s) => s !== key),
                        )
                      }
                    />
                    {label}
                  </label>
                ))}
              </fieldset>
            </section>
          </DemoLock>
        </div>
        <aside className="panel export-card">
          <div className="report-sheet">
            <div className="mini-brand">
              {logo && <img src={logo} alt="Report logo preview" />}
              {organization || "StatDash"}
            </div>
            <h2>{title}</h2>
            <p>{subtitle}</p>
            <hr />
            <span>
              {analysis.profile.rows.toLocaleString()} rows ·{" "}
              {analysis.profile.columns} columns
            </span>
            <small>{new Date().toLocaleDateString()}</small>
          </div>
          <div className="export-actions">
            <button
              className="btn primary"
              onClick={() => download("pdf")}
              disabled={!!busy}
            >
              {busy === "pdf" ? (
                <LoaderCircle className="spin" size={16} aria-hidden="true" />
              ) : (
                <FileText size={16} aria-hidden="true" />
              )}
              Export PDF
            </button>
            <button
              className="btn"
              onClick={() => download("docx")}
              disabled={!!busy}
            >
              {busy === "docx" ? (
                <LoaderCircle className="spin" size={16} aria-hidden="true" />
              ) : (
                <FileText size={16} aria-hidden="true" />
              )}
              Export DOCX
            </button>
          </div>
          <p className="safe-note">
            <ShieldCheck size={15} aria-hidden="true" /> The report is built
            from the same result and settings shown on screen. {sections.length}{" "}
            of {choices.length} sections selected.
          </p>
          <div className="reproduce">
            <h3 className="sub-head">Reproduce in code</h3>
            <p>
              A commented script that reads the original file with the same
              parsing, types, filters, and settings, and recomputes every result
              with pandas/SciPy or base R.
            </p>
            {DEMO && (
              <p>
                Try it with the{" "}
                <a href={demoUrl("retail_performance.csv")} download>
                  demo dataset (CSV)
                </a>
                .
              </p>
            )}
            <div className="export-actions">
              <button
                className="btn"
                onClick={() => downloadScript("python")}
                disabled={!!busy}
              >
                {busy === "python" ? (
                  <LoaderCircle className="spin" size={16} aria-hidden="true" />
                ) : (
                  <FileCode size={16} aria-hidden="true" />
                )}
                Python script
              </button>
              <button
                className="btn"
                onClick={() => downloadScript("r")}
                disabled={!!busy}
              >
                {busy === "r" ? (
                  <LoaderCircle className="spin" size={16} aria-hidden="true" />
                ) : (
                  <FileCode size={16} aria-hidden="true" />
                )}
                R script
              </button>
            </div>
          </div>
        </aside>
      </div>
    </>
  );
}
