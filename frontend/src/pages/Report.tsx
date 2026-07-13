import { useState } from "react";
import {
  BarChart3,
  Check,
  FileText,
  LoaderCircle,
  ShieldCheck,
} from "lucide-react";
import type { AnalysisResult } from "../types";
import { API } from "../lib/api";
import { CardHead, PageTitle } from "../components/ui";

export function Report({ analysis }: { analysis: AnalysisResult }) {
  const [title, setTitle] = useState(
    `${analysis.profile.filename} — Statistical Profile`,
  );
  const [organization, setOrganization] = useState("");
  const [subtitle, setSubtitle] = useState(
    "Exploratory data quality and statistical analysis",
  );
  const [logo, setLogo] = useState<string | null>(null);
  const [sections, setSections] = useState([
    "metadata",
    "quality",
    "types",
    "descriptive",
    "missingness",
    "outliers",
    "normality",
    "correlation",
    "charts",
    "limitations",
  ]);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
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
  const download = async (kind: "pdf" | "docx") => {
    setBusy(kind);
    setError("");
    try {
      const response = await fetch(
        `${API}/api/v1/sessions/${analysis.profile.sessionId}/reports/${kind}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            report: {
              title,
              subtitle,
              organization,
              preparedFor: "",
              logoDataUrl: logo,
              includedSections: sections,
            },
            analysis: analysis.config,
          }),
        },
      );
      if (!response.ok) {
        const body = await response.json();
        throw new Error(body?.error?.message ?? "Report generation failed.");
      }
      const url = URL.createObjectURL(await response.blob());
      const a = document.createElement("a");
      a.href = url;
      a.download = `statdash-report.${kind}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy("");
    }
  };
  const choices = [
    ["metadata", "Dataset metadata"],
    ["quality", "Data-quality summary"],
    ["types", "Column-type summary"],
    ["descriptive", "Descriptive statistics"],
    ["missingness", "Missing-value report"],
    ["outliers", "Outlier diagnostics"],
    ["normality", "Normality results"],
    ["correlation", "Correlation results"],
    ["charts", "Selected charts"],
    ["limitations", "Warnings & limitations"],
  ];
  return (
    <>
      <PageTitle
        title="Report builder"
        desc="Configuration is sent to the canonical analysis and report engine."
      />
      {error && (
        <div className="error-banner" role="alert">
          {error}
        </div>
      )}
      <div className="report-grid">
        <section className="card report-form">
          <CardHead title="Report details" sub="Applied to both PDF and DOCX" />
          <label>
            Report title
            <input value={title} onChange={(e) => setTitle(e.target.value)} />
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
          <h3>Included sections</h3>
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
              <span>{sections.includes(key) && <Check size={13} />}</span>
              {label}
            </label>
          ))}
        </section>
        <aside className="card export-card">
          <div className="report-sheet">
            <div className="mini-brand">
              {logo ? (
                <img src={logo} alt="Report logo preview" />
              ) : (
                <BarChart3 />
              )}{" "}
              {organization || "STATDASH"}
            </div>
            <h2>{title}</h2>
            <p>{subtitle}</p>
            <div />
            <span>
              {analysis.profile.rows.toLocaleString()} rows ·{" "}
              {analysis.profile.columns} columns
            </span>
            <small>{new Date().toLocaleDateString()}</small>
          </div>
          <button
            className="export-pdf"
            onClick={() => download("pdf")}
            disabled={!!busy}
          >
            {busy === "pdf" ? <LoaderCircle className="spin" /> : <FileText />}{" "}
            Export PDF
          </button>
          <button
            className="export-docx"
            onClick={() => download("docx")}
            disabled={!!busy}
          >
            {busy === "docx" ? <LoaderCircle className="spin" /> : <FileText />}{" "}
            Export DOCX
          </button>
          <p className="safe-note">
            <ShieldCheck /> Dashboard and report use the same canonical result
            and configuration.
          </p>
        </aside>
      </div>
    </>
  );
}
