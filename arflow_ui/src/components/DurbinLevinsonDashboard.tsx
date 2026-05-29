import type { Data, Layout } from "plotly.js";
import { useQuery } from "@tanstack/react-query";

import { fetchDurbinLevinson } from "../api/timeseries";
import { queryKeys } from "../api/queryKeys";
import { Plot } from "./Plot";
import { StatusBanner } from "./StatusBanner";

const NAMESPACE = "arima" as const;

const BASE_LAYOUT: Partial<Layout> = {
  margin: { l: 48, r: 16, t: 40, b: 32 },
  paper_bgcolor: "transparent",
  plot_bgcolor: "transparent",
  font: { family: "system-ui, sans-serif", size: 12, color: "#e8e8ea" },
  xaxis: { title: { text: "lag" }, gridcolor: "#2a2a2e", zerolinecolor: "#3a3a3e" },
  yaxis: { gridcolor: "#2a2a2e", zerolinecolor: "#3a3a3e" },
};

export function DurbinLevinsonDashboard() {
  const query = useQuery({
    queryKey: queryKeys.durbinLevinson(NAMESPACE),
    queryFn: () => fetchDurbinLevinson(NAMESPACE),
  });

  const d = query.data;

  const comparisonData: Data[] = d
    ? [
        {
          type: "scatter",
          mode: "lines+markers",
          name: "Durbin-Levinson",
          x: d.lags,
          y: d.durbin_levinson,
          line: { color: "#7aa2f7", width: 1.5 },
          marker: { color: "#7aa2f7", size: 7 },
          hovertemplate: "lag %{x}<br>DL: %{y:.6f}<extra></extra>",
        },
        {
          type: "scatter",
          mode: "lines+markers",
          name: "Statsmodels",
          x: d.lags,
          y: d.statsmodels_pacf,
          line: { color: "#bb9af7", width: 1.5, dash: "dot" },
          marker: { color: "#bb9af7", size: 7 },
          hovertemplate: "lag %{x}<br>SM: %{y:.6f}<extra></extra>",
        },
      ]
    : [];

  const diffData: Data[] = d
    ? [
        {
          type: "bar",
          x: d.lags,
          y: d.difference,
          marker: { color: "#f7768e" },
          width: 0.08,
          hovertemplate: "lag %{x}<br>diff: %{y:.6e}<extra></extra>",
        },
        {
          type: "scatter",
          mode: "markers",
          x: d.lags,
          y: d.difference,
          marker: { color: "#f7768e", size: 7 },
          showlegend: false,
          hoverinfo: "skip",
        },
      ]
    : [];

  return (
    <section className="panel">
      <header className="panel__header">
        <div>
          <h2 className="panel__title">Durbin-Levinson PACF</h2>
          <p className="panel__subtitle">
            Manual Durbin-Levinson algorithm vs statsmodels built-in PACF.
            Differences should be near machine epsilon.
          </p>
        </div>
      </header>

      <StatusBanner isLoading={query.isLoading} error={query.error} />

      {d && (
        <>
          <div className="grid grid--two">
            <div className="plot-card">
              <Plot
                data={comparisonData}
                layout={{
                  ...BASE_LAYOUT,
                  title: { text: "DL vs Statsmodels PACF" },
                  height: 260,
                  showlegend: true,
                  legend: { orientation: "h", y: -0.25, x: 0.5, xanchor: "center" },
                  yaxis: { ...BASE_LAYOUT.yaxis, range: [-1.1, 1.1] },
                }}
                config={{ displayModeBar: false, responsive: true }}
                style={{ width: "100%", height: 260 }}
                useResizeHandler
              />
            </div>
            <div className="plot-card">
              <Plot
                data={diffData}
                layout={{
                  ...BASE_LAYOUT,
                  title: { text: "Difference (DL − Statsmodels)" },
                  height: 260,
                  showlegend: false,
                }}
                config={{ displayModeBar: false, responsive: true }}
                style={{ width: "100%", height: 260 }}
                useResizeHandler
              />
            </div>
          </div>

          <div className="plot-card">
            <table className="dl-table">
              <thead>
                <tr>
                  <th>Lag</th>
                  <th>Durbin-Levinson</th>
                  <th>Statsmodels PACF</th>
                  <th>Difference</th>
                </tr>
              </thead>
              <tbody>
                {d.lags.map((lag, i) => (
                  <tr key={lag}>
                    <td className="dl-table__lag">{lag}</td>
                    <td>{d.durbin_levinson[i].toFixed(10)}</td>
                    <td>{d.statsmodels_pacf[i].toFixed(10)}</td>
                    <td>{d.difference[i].toFixed(10)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </section>
  );
}
