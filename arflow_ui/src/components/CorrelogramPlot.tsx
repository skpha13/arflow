import type { Data, Layout } from "plotly.js";

import type { TimeSeries } from "../types/api";
import { Plot } from "./Plot";

const BASE_LAYOUT: Partial<Layout> = {
  margin: { l: 48, r: 16, t: 40, b: 32 },
  paper_bgcolor: "transparent",
  plot_bgcolor: "transparent",
  font: { family: "system-ui, sans-serif", size: 12, color: "#e8e8ea" },
  xaxis: { title: { text: "lag" }, gridcolor: "#2a2a2e", zerolinecolor: "#3a3a3e" },
  yaxis: { gridcolor: "#2a2a2e", zerolinecolor: "#3a3a3e", range: [-1.1, 1.1] },
  showlegend: false,
};

interface CorrelogramPlotProps {
  series: TimeSeries;
  title: string;
  color?: string;
  height?: number;
}

export function CorrelogramPlot({
  series,
  title,
  color = "#bb9af7",
  height = 260,
}: CorrelogramPlotProps) {
  const lags = series.arr.map((_, i) => i);

  const data: Data[] = [
    {
      type: "bar",
      x: lags,
      y: series.arr,
      marker: { color },
      width: 0.08,
      hovertemplate: "lag %{x}<br>%{y:.3f}<extra></extra>",
    },
    {
      type: "scatter",
      mode: "markers",
      x: lags,
      y: series.arr,
      marker: { color, size: 7 },
      hoverinfo: "skip",
    },
  ];

  return (
    <Plot
      data={data}
      layout={{ ...BASE_LAYOUT, title: { text: title }, height }}
      config={{ displayModeBar: false, responsive: true }}
      style={{ width: "100%", height }}
      useResizeHandler
    />
  );
}
