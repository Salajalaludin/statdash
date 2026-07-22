import { useRef, useState } from "react";
import {
  Activity,
  AlertTriangle,
  ArrowUp,
  BarChart3,
  FileSpreadsheet,
  FileText,
  FlaskConical,
  Gauge,
  LoaderCircle,
  Moon,
  ShieldCheck,
  Sparkles,
  Sun,
  UploadCloud,
} from "lucide-react";
import { API } from "../lib/api";
import { Brand } from "./ui";

export function Welcome({
  onDemo,
  onUpload,
  loading,
  error,
}: {
  onDemo: () => void;
  onUpload: (file: File, options: Record<string, string>) => void;
  loading: boolean;
  error: string;
}) {
  const input = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [dark, setDark] = useState(false);
  const [options, setOptions] = useState({
    delimiter: "",
    encoding: "",
    decimal: ".",
    thousands: "",
    header_row: "0",
    sheet: "",
    missing_tokens: "[]",
  });
  return (
    <main className={`welcome ${dark ? "dark" : ""}`}>
      <header className="welcome-head">
        <Brand />
        <nav aria-label="Product">
          <a href="#features">Features</a>
          <a href="#workflow">Workflow</a>
          <a href={`${API}/docs`} target="_blank" rel="noreferrer">
            API documentation
          </a>
        </nav>
        <button
          className="theme-btn"
          aria-label="Toggle theme"
          onClick={() => setDark(!dark)}
        >
          {dark ? <Sun size={17} /> : <Moon size={17} />}
        </button>
      </header>
      <section className="hero">
        <div className="eyebrow">
          <Sparkles size={14} /> Statistical analysis, without the setup tax
        </div>
        <h1>
          Turn tabular data into
          <br />
          <em>clear statistical insight.</em>
        </h1>
        <p>
          Upload CSV or Excel data, inspect quality, run responsible analysis,
          and export a report generated from the same results you see.
        </p>
        {error && (
          <div className="error-banner" role="alert">
            <AlertTriangle size={17} />
            <span>{error}</span>
          </div>
        )}
        <button
          type="button"
          className="dropzone"
          onClick={() => input.current?.click()}
          onDragOver={(event) => event.preventDefault()}
          onDrop={(event) => {
            event.preventDefault();
            setFile(event.dataTransfer.files[0] ?? null);
          }}
          aria-label="Choose a CSV or Excel dataset"
        >
          <input
            ref={input}
            type="file"
            accept=".csv,.xlsx,.xls"
            hidden
            onChange={(event) => setFile(event.target.files?.[0] ?? null)}
          />
          <div className="upload-icon">
            <UploadCloud size={26} />
          </div>
          <div>
            <strong>{file?.name ?? "Drop your dataset here"}</strong>
            <span>
              {file
                ? "Configure parsing before analysis"
                : "or click to browse your files"}
            </span>
          </div>
          <small>
            CSV, XLSX, XLS · Deployment-configured size limit · 100,000 rows
          </small>
        </button>
        {file && (
          <div className="import-options" aria-label="Import configuration">
            <label>
              Delimiter
              <input
                value={options.delimiter}
                placeholder="Auto"
                onChange={(e) =>
                  setOptions({ ...options, delimiter: e.target.value })
                }
              />
            </label>
            <label>
              Encoding
              <input
                value={options.encoding}
                placeholder="Auto"
                onChange={(e) =>
                  setOptions({ ...options, encoding: e.target.value })
                }
              />
            </label>
            <label>
              Decimal
              <select
                value={options.decimal}
                onChange={(e) =>
                  setOptions({ ...options, decimal: e.target.value })
                }
              >
                <option>.</option>
                <option>,</option>
              </select>
            </label>
            <label>
              Thousands
              <input
                value={options.thousands}
                placeholder="None"
                onChange={(e) =>
                  setOptions({ ...options, thousands: e.target.value })
                }
              />
            </label>
            <label>
              Header row
              <input
                type="number"
                min="0"
                max="100"
                value={options.header_row}
                onChange={(e) =>
                  setOptions({ ...options, header_row: e.target.value })
                }
              />
            </label>
            <label>
              Excel sheet
              <input
                value={options.sheet}
                placeholder="First sheet"
                onChange={(e) =>
                  setOptions({ ...options, sheet: e.target.value })
                }
              />
            </label>
            <label>
              Missing tokens (JSON)
              <input
                value={options.missing_tokens}
                placeholder='["NA","N/A"]'
                onChange={(e) =>
                  setOptions({ ...options, missing_tokens: e.target.value })
                }
              />
            </label>
            <button
              className="primary-small"
              disabled={loading}
              onClick={() => onUpload(file, options)}
            >
              {loading ? <LoaderCircle className="spin" /> : <Activity />}{" "}
              Analyze dataset
            </button>
          </div>
        )}
        <div className="or">
          <span />
          or explore instantly
          <span />
        </div>
        <button className="demo-btn" onClick={onDemo} disabled={loading}>
          {loading ? (
            <LoaderCircle className="spin" size={18} />
          ) : (
            <FileSpreadsheet size={18} />
          )}{" "}
          Try retail demo dataset <ArrowUp className="rotate" size={16} />
        </button>
        <div className="privacy">
          <ShieldCheck size={14} /> Files are temporary and access expires
          automatically after 30 minutes.
        </div>
      </section>
      <section className="trust" id="features">
        <span>Everything you need for responsible analysis</span>
        <div>
          <article>
            <Gauge />
            <b>Profile</b>
            <small>Quality, missingness, types</small>
          </article>
          <article>
            <FlaskConical />
            <b>Analyze</b>
            <small>Descriptive & diagnostic tests</small>
          </article>
          <article>
            <BarChart3 />
            <b>Visualize</b>
            <small>Data-driven statistical charts</small>
          </article>
          <article>
            <FileText />
            <b>Report</b>
            <small>Configured PDF & DOCX export</small>
          </article>
        </div>
      </section>
      <section id="workflow" className="sr-only">
        Upload, configure, review schema, analyze, and export.
      </section>
      <footer>
        <span>StatDash · Developer starter kit</span>
        <span>Transparent, responsible statistics.</span>
      </footer>
    </main>
  );
}
