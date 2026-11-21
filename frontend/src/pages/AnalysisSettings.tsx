import { useState } from "react";
import { Download, RefreshCw } from "lucide-react";
import type { AnalysisConfig, AnalysisResult } from "../types";
import { downloadFile } from "../components/charts";
import { CardHead, PageTitle } from "../components/ui";
import { FilterEditor } from "../components/FilterEditor";

export function AnalysisSettings({
  analysis,
  onApply,
}: {
  analysis: AnalysisResult;
  onApply: (config: AnalysisConfig) => void;
}) {
  const [config, setConfig] = useState(analysis.config);
  const columns = analysis.profile.columnsProfile;
  const toggle = (
    key: "selectedColumns" | "excludedColumns",
    column: string,
    checked: boolean,
  ) => {
    const other =
      key === "selectedColumns" ? "excludedColumns" : "selectedColumns";
    setConfig({
      ...config,
      [key]: checked
        ? [...config[key], column]
        : config[key].filter((item) => item !== column),
      [other]: checked
        ? config[other].filter((item) => item !== column)
        : config[other],
    });
  };
  return (
    <>
      <PageTitle
        title="Analysis settings"
        desc="Configure reproducible statistical behavior and save the exact settings used."
      >
        <>
          <button
            className="btn"
            onClick={() =>
              downloadFile(
                "statdash-analysis-config.json",
                JSON.stringify(config, null, 2),
                "application/json",
              )
            }
          >
            <Download size={15} aria-hidden="true" /> Download JSON
          </button>
          <button className="btn primary" onClick={() => onApply(config)}>
            <RefreshCw size={16} aria-hidden="true" /> Apply and rerun
          </button>
        </>
      </PageTitle>
      <section className="panel">
        <CardHead
          title="Row filters"
          sub="Analyse one segment. Conditions combine with AND; missing values never match a value condition."
        />
        <FilterEditor
          filters={config.filters ?? []}
          options={analysis.filterOptions ?? []}
          onChange={(filters) => setConfig({ ...config, filters })}
        />
      </section>
      <div className="settings-grid">
        <section className="panel settings-form">
          <CardHead
            title="Statistical configuration"
            sub="Stored with the canonical result and included in reports"
          />
          <label>
            Significance level (α)
            <input
              aria-label="Significance level"
              type="number"
              min="0.001"
              max="0.2"
              step="0.001"
              value={config.significanceLevel}
              onChange={(e) =>
                setConfig({
                  ...config,
                  significanceLevel: Number(e.target.value),
                })
              }
            />
          </label>
          <label>
            Correlation method
            <select
              aria-label="Correlation method"
              value={config.correlationMethod}
              onChange={(e) =>
                setConfig({
                  ...config,
                  correlationMethod: e.target
                    .value as AnalysisConfig["correlationMethod"],
                })
              }
            >
              <option value="pearson">Pearson</option>
              <option value="spearman">Spearman</option>
            </select>
          </label>
          <label>
            Missing-data strategy
            <select
              aria-label="Missing data strategy"
              value={config.missingStrategy}
              onChange={(e) =>
                setConfig({
                  ...config,
                  missingStrategy: e.target
                    .value as AnalysisConfig["missingStrategy"],
                })
              }
            >
              <option value="available_case">Available case / pairwise</option>
              <option value="listwise">Listwise</option>
            </select>
          </label>
          <label>
            Normality sample limit
            <input
              aria-label="Normality sample limit"
              type="number"
              min="3"
              max="5000"
              value={config.normalitySampleLimit}
              onChange={(e) =>
                setConfig({
                  ...config,
                  normalitySampleLimit: Number(e.target.value),
                })
              }
            />
          </label>
          <label>
            Random seed
            <input
              aria-label="Random seed"
              type="number"
              min="0"
              max="2147483647"
              value={config.randomSeed}
              onChange={(e) =>
                setConfig({ ...config, randomSeed: Number(e.target.value) })
              }
            />
          </label>
          <label>
            Top categories
            <input
              aria-label="Top categories"
              type="number"
              min="1"
              max="50"
              value={config.topCategories}
              onChange={(e) =>
                setConfig({ ...config, topCategories: Number(e.target.value) })
              }
            />
          </label>
        </section>
        <section className="panel column-picker">
          <CardHead
            title="Column scope"
            sub="Empty selection means every eligible, non-excluded column"
          />
          <div className="scope-head">
            <b>Column</b>
            <b>Include only</b>
            <b>Exclude</b>
          </div>
          {columns.map((column) => (
            <div
              key={column.name}
              className={
                config.excludedColumns.includes(column.name)
                  ? "is-excluded"
                  : undefined
              }
            >
              <span>
                <b className="col-name">{column.name}</b>
                <small>{column.type}</small>
              </span>
              <input
                aria-label={`Select ${column.name}`}
                type="checkbox"
                checked={config.selectedColumns.includes(column.name)}
                onChange={(e) =>
                  toggle("selectedColumns", column.name, e.target.checked)
                }
              />
              <input
                aria-label={`Exclude setting ${column.name}`}
                type="checkbox"
                checked={config.excludedColumns.includes(column.name)}
                onChange={(e) =>
                  toggle("excludedColumns", column.name, e.target.checked)
                }
              />
            </div>
          ))}
        </section>
      </div>
    </>
  );
}
