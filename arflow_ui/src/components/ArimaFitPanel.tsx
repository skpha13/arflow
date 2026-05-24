import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";

import { postFitArima } from "../api/timeseries";
import { queryKeys } from "../api/queryKeys";
import { DEFAULT_ARIMA_PARAMS } from "../types/api";
import type { ArimaFitResponse, ArimaParams } from "../types/api";
import { StatusBanner } from "./StatusBanner";

interface ArimaFitPanelProps {
  onFitted: (response: ArimaFitResponse) => void;
}

export function ArimaFitPanel({ onFitted }: ArimaFitPanelProps) {
  const qc = useQueryClient();
  const [params, setParams] = useState<ArimaParams>(DEFAULT_ARIMA_PARAMS);
  const [lastFit, setLastFit] = useState<ArimaFitResponse | null>(null);

  const mutation = useMutation({
    mutationFn: () => postFitArima(params),
    onSuccess: (response) => {
      setLastFit(response);
      qc.invalidateQueries({ queryKey: queryKeys.predict("arima") });
      onFitted(response);
    },
  });

  const setField = (key: keyof ArimaParams) => (value: number) =>
    setParams((p) => ({ ...p, [key]: value }));

  return (
    <article className="card">
      <h3 className="card__title">ARIMA</h3>
      <p className="card__subtitle">Manual (p, d, q)</p>

      <div className="form-row">
        <NumberField label="p" value={params.p} min={0} onChange={setField("p")} />
        <NumberField label="d" value={params.d} min={0} onChange={setField("d")} />
        <NumberField label="q" value={params.q} min={0} onChange={setField("q")} />
      </div>

      <button
        type="button"
        className="btn btn--primary btn--block"
        onClick={() => mutation.mutate()}
        disabled={mutation.isPending}
      >
        {mutation.isPending ? "Fitting…" : "Fit"}
      </button>

      <StatusBanner isLoading={false} error={mutation.error} />

      {lastFit && (
        <dl className="result">
          <div>
            <dt>status</dt>
            <dd>{lastFit.status}</dd>
          </div>
          <div>
            <dt>order</dt>
            <dd>
              ({lastFit.params.p}, {lastFit.params.d}, {lastFit.params.q})
            </dd>
          </div>
        </dl>
      )}
    </article>
  );
}

interface NumberFieldProps {
  label: string;
  value: number;
  min?: number;
  max?: number;
  step?: number;
  onChange: (value: number) => void;
}

function NumberField({ label, value, min, max, step, onChange }: NumberFieldProps) {
  return (
    <label className="field">
      <span className="field__label">{label}</span>
      <input
        className="field__input"
        type="number"
        value={value}
        min={min}
        max={max}
        step={step}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    </label>
  );
}
