import { useQuery } from "@tanstack/react-query";
import type { Data, Layout } from "plotly.js";

import { fetchGroundTruth, fetchPredict } from "../api/timeseries";
import { queryKeys } from "../api/queryKeys";
import type { TimeSeries } from "../types/api";
import { Plot } from "./Plot";
import { StatusBanner } from "./StatusBanner";

const LAYOUT: Partial<Layout> = {
  margin: { l: 48, r: 16, t: 32, b: 32 },
  paper_bgcolor: "transparent",
  plot_bgcolor: "transparent",
  font: { family: "system-ui, sans-serif", size: 12, color: "#e8e8ea" },
  xaxis: { gridcolor: "#2a2a2e", zerolinecolor: "#3a3a3e" },
  yaxis: { gridcolor: "#2a2a2e", zerolinecolor: "#3a3a3e" },
  legend: { orientation: "h", x: 0, y: 1.12 },
  height: 360,
};

interface PredictionsPanelProps {
  arimaFitted: boolean;
  autoArimaFitted: boolean;
}

export function PredictionsPanel({
  arimaFitted,
  autoArimaFitted,
}: PredictionsPanelProps) {
  const groundTruthQuery = useQuery({
    queryKey: queryKeys.groundTruth("arima"),
    queryFn: () => fetchGroundTruth("arima"),
  });
  const arimaQuery = useQuery({
    queryKey: queryKeys.predict("arima"),
    queryFn: () => fetchPredict("arima"),
    enabled: arimaFitted,
  });
  const autoArimaQuery = useQuery({
    queryKey: queryKeys.predict("auto_arima"),
    queryFn: () => fetchPredict("auto_arima"),
    enabled: autoArimaFitted,
  });

  const data: Data[] = [];
  if (groundTruthQuery.data) data.push(makeTrace("ground truth", groundTruthQuery.data, "#a9b1d6"));
  if (arimaQuery.data) data.push(makeTrace("arima", arimaQuery.data, "#7aa2f7"));
  if (autoArimaQuery.data) data.push(makeTrace("auto-arima", autoArimaQuery.data, "#f7768e"));

  const error =
    groundTruthQuery.error || arimaQuery.error || autoArimaQuery.error;
  const isLoading =
    groundTruthQuery.isLoading ||
    (arimaFitted && arimaQuery.isLoading) ||
    (autoArimaFitted && autoArimaQuery.isLoading);

  return (
    <article className="card card--wide">
      <h3 className="card__title">Predictions vs Ground Truth</h3>
      <p className="card__subtitle">
        {arimaFitted || autoArimaFitted
          ? "Fitted-model forecasts overlaid on the held-out series."
          : "Fit at least one model to see its forecast."}
      </p>

      <StatusBanner isLoading={isLoading} error={error} />

      <Plot
        data={data}
        layout={LAYOUT}
        config={{ displayModeBar: false, responsive: true }}
        style={{ width: "100%", height: 360 }}
        useResizeHandler
      />
    </article>
  );
}

function makeTrace(name: string, series: TimeSeries, color: string): Data {
  return {
    type: "scatter",
    mode: "lines+markers",
    name,
    y: series.arr,
    line: { color, width: 2 },
    marker: { color, size: 5 },
    hovertemplate: `${name}: %{y:.4f}<extra></extra>`,
  };
}
