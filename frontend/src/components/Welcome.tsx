import { useRef, useState } from "react";
import {
  AlertTriangle,
  BookOpen,
  FileSpreadsheet,
  LoaderCircle,
  ShieldCheck,
  Upload,
} from "lucide-react";
import { API } from "../lib/api";
import { Band, KeyPanel } from "./ui";

const checks = [
  ["Encoding and delimiter", "Detected automatically unless you set them."],
  ["Semantic types", "Inferred per column; you confirm or override them."],
  ["Missing values", "Counted per column with your missing tokens."],
  ["Duplicates", "Reported, never deleted."],
];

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
  const [dragging, setDragging] = useState(false);
  const [options, setOptions] = useState({
    delimiter: "",
    encoding: "",
    decimal: ".",
    thousands: "",
    header_row: "0",
    sheet: "",
    missing_tokens: "[]",
  });
  const set = (key: keyof typeof options) => (value: string) =>
    setOptions({ ...options, [key]: value });
  const isExcel = file ? /\.xlsx?$/i.test(file.name) : false;
  return (
    <div className="shell entry">
      <Band
        sheet="New sheet"
        actions={
          <a
            className="band-link"
            href={`${API}/docs`}
            target="_blank"
            rel="noreferrer"
          >
            <BookOpen size={16} aria-hidden="true" /> API docs
          </a>
        }
      >
        <span className="band-muted">No dataset loaded</span>
      </Band>
      <main className="entry-work">
        <div className="entry-column">
          <h1>Open a dataset</h1>
          <p className="lede">
            StatDash reads one CSV or Excel file, shows you how it was parsed,
            and waits for you to confirm the column types before it computes
            anything.
          </p>
          {error && (
            <div className="error-banner" role="alert">
              <AlertTriangle size={17} aria-hidden="true" />
              <span>{error}</span>
            </div>
          )}
          <button
            type="button"
            className={`file-field${dragging ? " dragging" : ""}${file ? " chosen" : ""}`}
            onClick={() => input.current?.click()}
            onDragOver={(event) => {
              event.preventDefault();
              setDragging(true);
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={(event) => {
              event.preventDefault();
              setDragging(false);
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
            {file ? (
              <FileSpreadsheet size={22} aria-hidden="true" />
            ) : (
              <Upload size={22} aria-hidden="true" />
            )}
            <span>
              <strong>{file?.name ?? "Choose a file or drop it here"}</strong>
              <small>
                {file
                  ? `${(file.size / 1024).toLocaleString(undefined, { maximumFractionDigits: 1 })} KB · change file`
                  : "CSV, XLSX or XLS · up to 100,000 rows · size limit set by your deployment"}
              </small>
            </span>
          </button>

          {file && (
            <fieldset className="parse-options">
              <legend>Parsing</legend>
              <label>
                Delimiter
                <input
                  value={options.delimiter}
                  placeholder="Auto"
                  onChange={(e) => set("delimiter")(e.target.value)}
                />
              </label>
              <label>
                Encoding
                <input
                  value={options.encoding}
                  placeholder="Auto"
                  onChange={(e) => set("encoding")(e.target.value)}
                />
              </label>
              <label>
                Decimal
                <select
                  value={options.decimal}
                  onChange={(e) => set("decimal")(e.target.value)}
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
                  onChange={(e) => set("thousands")(e.target.value)}
                />
              </label>
              <label>
                Header row
                <input
                  type="number"
                  min="0"
                  max="100"
                  value={options.header_row}
                  onChange={(e) => set("header_row")(e.target.value)}
                />
              </label>
              <label>
                Excel sheet
                <input
                  value={options.sheet}
                  placeholder={isExcel ? "First sheet" : "Excel only"}
                  disabled={!isExcel}
                  onChange={(e) => set("sheet")(e.target.value)}
                />
              </label>
              <label className="wide">
                Missing tokens (JSON list)
                <input
                  value={options.missing_tokens}
                  placeholder='["NA","N/A"]'
                  spellCheck={false}
                  onChange={(e) => set("missing_tokens")(e.target.value)}
                />
              </label>
              <button
                className="btn primary"
                disabled={loading}
                onClick={() => onUpload(file, options)}
              >
                {loading && (
                  <LoaderCircle className="spin" size={16} aria-hidden="true" />
                )}
                Analyze dataset
              </button>
            </fieldset>
          )}

          <div className="demo-row">
            <p>
              <b>No file at hand?</b> The retail demo is 12,480 synthetic orders
              with missing revenue and discount values left in on purpose.
            </p>
            <button className="btn" onClick={onDemo} disabled={loading}>
              {loading && (
                <LoaderCircle className="spin" size={16} aria-hidden="true" />
              )}
              Try retail demo dataset
            </button>
          </div>
        </div>
        <KeyPanel>
          <h2 className="key-title key-checks-title">
            Checked before analysis
          </h2>
          <dl className="key-checks">
            {checks.map(([title, detail]) => (
              <div key={title}>
                <dt>{title}</dt>
                <dd>{detail}</dd>
              </div>
            ))}
          </dl>
          <p className="key-session">
            <ShieldCheck size={15} aria-hidden="true" />
            Files stay in a temporary session that is deleted after 30 minutes,
            or as soon as you start a new analysis.
          </p>
        </KeyPanel>
      </main>
    </div>
  );
}
