import type { Data, Layout } from "plotly.js";

import type { TimeSeries } from "../types/api";
import { Plot } from "./Plot";

const BASE_LAYOUT: Partial<Layout> = {
  margin: { l: 48, r: 16, t: 32, b: 32 },
  paper_bgcolor: "transparent",
  plot_bgcolor: "transparent",
  font: { family: "system-ui, sans-serif", size: 12, color: "#e8e8ea" },
  xaxis: { gridcolor: "#2a2a2e", zerolinecolor: "#3a3a3e" },
  yaxis: { gridcolor: "#2a2a2e", zerolinecolor: "#3a3a3e" },
  showlegend: false,
};

interface SeriesPlotProps {
  series: TimeSeries;
  title?: string;
  color?: string;
  height?: number;
}

export function SeriesPlot({
  series,
  title,
  color = "#7aa2f7",
  height = 280,
}: SeriesPlotProps) {
  const data: Data[] = [
    {
      type: "scatter",
      mode: "lines",
      y: series.arr,
      line: { color, width: 1.5 },
      hovertemplate: "%{y:.4f}<extra></extra>",
    },
  ];

  return (
    <Plot
      data={data}
      layout={{ ...BASE_LAYOUT, title: title ? { text: title } : undefined, height }}
      config={{ displayModeBar: false, responsive: true }}
      style={{ width: "100%", height }}
      useResizeHandler
    />
  );
}
