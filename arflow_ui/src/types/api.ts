export type FitStatus = "fitted" | "unfit";

export interface TimeSeries {
  arr: number[];
  dtype: string;
  shape: number[];
}

export interface ArimaParams {
  p: number;
  d: number;
  q: number;
}

export interface ArimaFitResponse {
  status: FitStatus;
  params: ArimaParams;
}

export interface AutoArimaParams {
  max_p: number;
  max_d: number;
  max_q: number;
  maxiter: number;
  stepwise: boolean;
  random: boolean;
}

export interface AutoArimaFitResponse {
  status: FitStatus;
  params: ArimaParams;
}

export interface DurbinLevinsonResponse {
  lags: number[];
  durbin_levinson: number[];
  statsmodels_pacf: number[];
  difference: number[];
}

export interface ErrorBody {
  error: string;
  message: string;
  traceback: string;
}

export const DEFAULT_AUTO_ARIMA_PARAMS: AutoArimaParams = {
  max_p: 5,
  max_d: 2,
  max_q: 5,
  maxiter: 50,
  stepwise: false,
  random: false,
};

export const DEFAULT_ARIMA_PARAMS: ArimaParams = {
  p: 1,
  d: 1,
  q: 1,
};
