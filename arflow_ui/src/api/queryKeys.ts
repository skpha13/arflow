import type { Namespace } from "./timeseries";

export const queryKeys = {
  series: (n: Namespace) => [n, "series"] as const,
  acf: (n: Namespace) => [n, "acf"] as const,
  pacf: (n: Namespace) => [n, "pacf"] as const,
  predict: (n: Namespace) => [n, "predict"] as const,
  groundTruth: (n: Namespace) => [n, "ground_truth"] as const,
  durbinLevinson: (n: Namespace) => [n, "durbin_levinson"] as const,
  all: (n: Namespace) => [n] as const,
};
