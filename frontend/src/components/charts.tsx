import type { DistributionResult } from "../types";
import { fmt } from "./ui";

export function Histogram({
  distribution,
}: {
  distribution?: DistributionResult;
}) {
  const bins = distribution?.histogram ?? [];
  const maximum = Math.max(1, ...bins.map((b) => b.count));
  return (
    <div
      className="histogram"
      role="img"
      aria-label={`${distribution?.column ?? "Variable"} histogram with ${bins.length} bins`}
    >
      <div className="y-labels">
        <span>{maximum.toLocaleString()}</span>
        <span>{Math.round(maximum / 2).toLocaleString()}</span>
        <span>0</span>
      </div>
      <div className="plot-grid">
        <div className="bars">
          {bins.map((bin, i) => (
            <i
              key={i}
              title={`${fmt(bin.start)}–${fmt(bin.end)}: ${bin.count}`}
              style={{ height: `${(bin.count / maximum) * 100}%` }}
            />
          ))}
        </div>
      </div>
      <div className="x-axis">
        <span>{fmt(bins[0]?.start)}</span>
        <span>{fmt(bins.at(-1)?.end)}</span>
      </div>
    </div>
  );
}
export function downloadFile(
  filename: string,
  content: BlobPart,
  type?: string,
) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
export function downloadHistogram(distribution: DistributionResult) {
  const bins = distribution.histogram;
  const maximum = Math.max(1, ...bins.map((b) => b.count));
  const bars = bins
    .map(
      (bin, index) =>
        `<rect x="${40 + (index * 520) / Math.max(1, bins.length)}" y="${245 - (bin.count / maximum) * 190}" width="${Math.max(1, 520 / Math.max(1, bins.length) - 2)}" height="${(bin.count / maximum) * 190}" fill="#219b80"/>`,
    )
    .join("");
  const safe = distribution.column.replace(/[<>&"]/g, "");
  downloadFile(
    `${safe}-histogram.svg`,
    `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="300" viewBox="0 0 600 300"><rect width="600" height="300" fill="white"/><text x="40" y="30" font-family="sans-serif" font-size="18" fill="#173d35">${safe} distribution</text><line x1="40" y1="245" x2="560" y2="245" stroke="#83918d"/>${bars}<text x="40" y="275" font-family="sans-serif" font-size="11">${fmt(bins[0]?.start)}</text><text x="520" y="275" font-family="sans-serif" font-size="11">${fmt(bins.at(-1)?.end)}</text></svg>`,
    "image/svg+xml",
  );
}
export function BarList({
  items,
}: {
  items: { label: string; count: number }[];
}) {
  const maximum = Math.max(1, ...items.map((item) => item.count));
  return (
    <div className="bar-list">
      {items.map((item) => (
        <div key={item.label}>
          <span title={item.label}>{item.label}</span>
          <i>
            <b style={{ width: `${(item.count / maximum) * 100}%` }} />
          </i>
          <strong>{item.count.toLocaleString()}</strong>
        </div>
      ))}
    </div>
  );
}
