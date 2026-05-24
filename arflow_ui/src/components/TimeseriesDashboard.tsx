import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  fetchAcf,
  fetchPacf,
  fetchSeries,
  postDiff,
  postReset,
} from "../api/timeseries";
import { queryKeys } from "../api/queryKeys";
import { CorrelogramPlot } from "./CorrelogramPlot";
import { SeriesPlot } from "./SeriesPlot";
import { StatusBanner } from "./StatusBanner";

const NAMESPACE = "arima" as const;

export function TimeseriesDashboard() {
  const qc = useQueryClient();
  const [diffCount, setDiffCount] = useState(0);

  const seriesQuery = useQuery({
    queryKey: queryKeys.series(NAMESPACE),
    queryFn: () => fetchSeries(NAMESPACE),
  });
  const acfQuery = useQuery({
    queryKey: queryKeys.acf(NAMESPACE),
    queryFn: () => fetchAcf(NAMESPACE),
  });
  const pacfQuery = useQuery({
    queryKey: queryKeys.pacf(NAMESPACE),
    queryFn: () => fetchPacf(NAMESPACE),
  });

  const invalidateAll = () =>
    qc.invalidateQueries({ queryKey: queryKeys.all(NAMESPACE) });

  const diffMutation = useMutation({
    mutationFn: () => postDiff(NAMESPACE),
    onSuccess: () => {
      setDiffCount((n) => n + 1);
      invalidateAll();
    },
  });
  const resetMutation = useMutation({
    mutationFn: () => postReset(NAMESPACE),
    onSuccess: () => {
      setDiffCount(0);
      invalidateAll();
    },
  });

  const isLoading =
    seriesQuery.isLoading || acfQuery.isLoading || pacfQuery.isLoading;
  const error =
    seriesQuery.error ||
    acfQuery.error ||
    pacfQuery.error ||
    diffMutation.error ||
    resetMutation.error;
  const isMutating = diffMutation.isPending || resetMutation.isPending;

  return (
    <section className="panel">
      <header className="panel__header">
        <div>
          <h2 className="panel__title">Timeseries Explorer</h2>
          <p className="panel__subtitle">
            Apply differencing and watch the ACF / PACF respond. The reset
            button restores the original series.
          </p>
        </div>
        <div className="panel__controls">
          <span className="badge">diffs applied: {diffCount}</span>
          <button
            type="button"
            className="btn btn--primary"
            onClick={() => diffMutation.mutate()}
            disabled={isMutating || isLoading}
          >
            Diff
          </button>
          <button
            type="button"
            className="btn"
            onClick={() => resetMutation.mutate()}
            disabled={isMutating || isLoading || diffCount === 0}
          >
            Reset
          </button>
        </div>
      </header>

      <StatusBanner isLoading={isLoading} error={error} />

      {seriesQuery.data && (
        <div className="plot-card">
          <SeriesPlot series={seriesQuery.data} title="Series" />
        </div>
      )}

      <div className="grid grid--two">
        {acfQuery.data && (
          <div className="plot-card">
            <CorrelogramPlot series={acfQuery.data} title="ACF" color="#7aa2f7" />
          </div>
        )}
        {pacfQuery.data && (
          <div className="plot-card">
            <CorrelogramPlot
              series={pacfQuery.data}
              title="PACF"
              color="#bb9af7"
            />
          </div>
        )}
      </div>
    </section>
  );
}
