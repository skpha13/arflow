import { apiGet, apiPost } from "./client";
import type {
  ArimaFitResponse,
  ArimaParams,
  AutoArimaFitResponse,
  AutoArimaParams,
  DurbinLevinsonResponse,
  TimeSeries,
} from "../types/api";

export type Namespace = "arima" | "auto_arima";

const ns = (n: Namespace, suffix: string) => `/${n}/timeseries${suffix}`;

export const fetchSeries = (n: Namespace) => apiGet<TimeSeries>(ns(n, ""));
export const fetchAcf = (n: Namespace) => apiGet<TimeSeries>(ns(n, "/acf"));
export const fetchPacf = (n: Namespace) => apiGet<TimeSeries>(ns(n, "/pacf"));
export const fetchPredict = (n: Namespace) =>
  apiGet<TimeSeries>(ns(n, "/predict"));
export const fetchGroundTruth = (n: Namespace) =>
  apiGet<TimeSeries>(ns(n, "/ground_truth"));
export const fetchDurbinLevinson = (n: Namespace) =>
  apiGet<DurbinLevinsonResponse>(ns(n, "/durbin-levinson"));

export const postDiff = (n: Namespace) => apiPost<TimeSeries>(ns(n, "/diff"));
export const postReset = (n: Namespace) => apiPost<TimeSeries>(ns(n, "/reset"));

export const postFitArima = (params: ArimaParams) =>
  apiPost<ArimaFitResponse>("/arima/timeseries/fit", params);

export const postFitAutoArima = (params: AutoArimaParams) =>
  apiPost<AutoArimaFitResponse>("/auto_arima/timeseries/fit", params);
