import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";

import { postFitAutoArima } from "../api/timeseries";
import { queryKeys } from "../api/queryKeys";
import { DEFAULT_AUTO_ARIMA_PARAMS } from "../types/api";
import type { AutoArimaFitResponse, AutoArimaParams } from "../types/api";
import { StatusBanner } from "./StatusBanner";

interface AutoArimaFitPanelProps {
  onFitted: (response: AutoArimaFitResponse) => void;
}

export function AutoArimaFitPanel({ onFitted }: AutoArimaFitPanelProps) {
  const qc = useQueryClient();
  const [params, setParams] = useState<AutoArimaParams>(DEFAULT_AUTO_ARIMA_PARAMS);
  const [lastFit, setLastFit] = useState<AutoArimaFitResponse | null>(null);

  const mutation = useMutation({
    mutationFn: () => postFitAutoArima(params),
    onSuccess: (response) => {
      setLastFit(response);
      qc.invalidateQueries({ queryKey: queryKeys.predict("auto_arima") });
      onFitted(response);
    },
  });

  const setNumber = (key: keyof AutoArimaParams) => (value: number) =>
    setParams((p) => ({ ...p, [key]: value }));
  const setBool = (key: keyof AutoArimaParams) => (value: boolean) =>
    setParams((p) => ({ ...p, [key]: value }));

  return (
    <article className="card">
      <h3 className="card__title">Auto-ARIMA</h3>
      <p className="card__subtitle">Search bounds &amp; strategy</p>

      <div className="form-row">
        <NumberField label="max_p" value={params.max_p} min={0} onChange={setNumber("max_p")} />
        <NumberField label="max_d" value={params.max_d} min={0} onChange={setNumber("max_d")} />
        <NumberField label="max_q" value={params.max_q} min={0} onChange={setNumber("max_q")} />
      </div>
      <div className="form-row">
        <NumberField
          label="maxiter"
          value={params.maxiter}
          min={1}
          onChange={setNumber("maxiter")}
        />
      </div>
      <div className="form-row form-row--checkboxes">
        <CheckboxField
          label="stepwise"
          value={params.stepwise}
          onChange={setBool("stepwise")}
        />
        <CheckboxField
          label="random"
          value={params.random}
          onChange={setBool("random")}
        />
      </div>

      <button
        type="button"
        className="btn btn--primary btn--block"
        onClick={() => mutation.mutate()}
        disabled={mutation.isPending}
      >
        {mutation.isPending ? "Searching…" : "Fit"}
      </button>

      <StatusBanner isLoading={false} error={mutation.error} />

      {lastFit && (
        <dl className="result">
          <div>
            <dt>status</dt>
            <dd>{lastFit.status}</dd>
          </div>
          <div>
            <dt>best order</dt>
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
  onChange: (value: number) => void;
}

function NumberField({ label, value, min, onChange }: NumberFieldProps) {
  return (
    <label className="field">
      <span className="field__label">{label}</span>
      <input
        className="field__input"
        type="number"
        value={value}
        min={min}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    </label>
  );
}

interface CheckboxFieldProps {
  label: string;
  value: boolean;
  onChange: (value: boolean) => void;
}

function CheckboxField({ label, value, onChange }: CheckboxFieldProps) {
  return (
    <label className="checkbox">
      <input
        type="checkbox"
        checked={value}
        onChange={(e) => onChange(e.target.checked)}
      />
      <span>{label}</span>
    </label>
  );
}
