from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor
from typing import Self

import numpy as np
from pmdarima.arima import ARIMA, AutoARIMA
from statsmodels.tsa.arima_process import arma_generate_sample
from statsmodels.tsa.statespace.tools import diff
from statsmodels.tsa.stattools import acf, pacf

from arflow.arima.store import ArimaStore
from arflow.fastapi.types import DurbinLevinsonResponse, TimeSeries
from arflow.logging_config import log_performance
from arflow.types import ArimaConfig, ArimaSharedConfig, AutoArimaConfig
from arflow.utils.exceptions import ArimaNotFittedError, InvalidArimaParametersError
from arflow.utils.multithreading import run_in_background


class Processor(ABC):
    def __init__(self, timeseries: np.ndarray, config: ArimaSharedConfig) -> None:
        self.config = config

        self.store = ArimaStore(data=timeseries, n_periods=self.config.n_periods)
        self.executor = ThreadPoolExecutor(
            max_workers=self.config.max_workers,
        )

        self.arima = None

    @log_performance()
    async def to_json(self) -> TimeSeries:
        arr = await run_in_background(self.executor, self.store.get)
        arr = np.asarray(arr).squeeze()

        return TimeSeries.from_array(arr)

    @log_performance()
    async def diff(self) -> Self:
        arr = await run_in_background(self.executor, self.store.get)
        diff_arr = await run_in_background(self.executor, diff, arr)

        self.store.update(arr=diff_arr)
        self.arima = None

        return self

    @log_performance()
    async def acf(self) -> TimeSeries:
        arr = await run_in_background(self.executor, self.store.get)
        acf_arr = await run_in_background(self.executor, acf, arr)
        acf_arr = np.asarray(acf_arr).squeeze()

        return TimeSeries.from_array(acf_arr)

    @log_performance()
    async def pacf(self) -> TimeSeries:
        arr = await run_in_background(self.executor, self.store.get)
        pacf_arr = await run_in_background(self.executor, pacf, arr)
        pacf_arr = np.asarray(pacf_arr).squeeze()

        return TimeSeries.from_array(pacf_arr)

    @log_performance()
    def ground_truth(self) -> TimeSeries:
        gt = self.store.ground_truth

        return TimeSeries.from_array(gt)

    @log_performance()
    async def reset(self) -> TimeSeries:
        await run_in_background(self.executor, self.store.reset)
        return await self.to_json()

    @log_performance()
    async def predict(self) -> TimeSeries:
        if self.arima is None:
            raise ArimaNotFittedError(
                "ARIMA model has not been fitted. "
                "Please call 'fit' before calling 'predict'."
            )

        prediction = await run_in_background(
            self.executor,
            self.arima.predict,
            n_periods=self.store.n_periods,
        )
        prediction = np.asarray(prediction).squeeze()

        return TimeSeries.from_array(prediction)

    @log_performance(log_args=["nlags"])
    async def durbin_levinson(
        self,
        nlags: int = 10,
    ) -> DurbinLevinsonResponse:
        ar_poly = np.r_[1, -np.asarray((1, -0.9))]
        arr = await run_in_background(
            self.executor,
            arma_generate_sample,
            ar_poly,
            np.array([1.0]),
            200,
            42,
        )

        def compute() -> tuple[np.ndarray, np.ndarray]:
            acf_values = acf(arr, nlags=nlags)[1:]

            dl_pacf = np.zeros(nlags)
            phi_matrix = np.zeros((nlags, nlags))

            dl_pacf[0] = acf_values[0]
            phi_matrix[0, 0] = acf_values[0]

            for lag in range(1, nlags):
                numerator_sum = np.sum(
                    phi_matrix[lag - 1, :lag] * acf_values[:lag][::-1]
                )
                denominator_sum = np.sum(phi_matrix[lag - 1, :lag] * acf_values[:lag])

                dl_pacf[lag] = (acf_values[lag] - numerator_sum) / (1 - denominator_sum)
                phi_matrix[lag, lag] = dl_pacf[lag]

                for j in range(lag):
                    phi_matrix[lag, j] = (
                        phi_matrix[lag - 1, j]
                        - dl_pacf[lag] * phi_matrix[lag - 1, lag - 1 - j]
                    )

            sm_pacf_vals = pacf(arr, nlags=nlags)[1:]
            return dl_pacf, np.array(sm_pacf_vals)

        dl_pacf, sm_pacf_vals = await run_in_background(self.executor, compute)
        diff = dl_pacf - sm_pacf_vals

        return DurbinLevinsonResponse(
            lags=list(range(1, nlags + 1)),
            durbin_levinson=dl_pacf.tolist(),
            statsmodels_pacf=sm_pacf_vals.tolist(),
            difference=diff.tolist(),
        )

    @abstractmethod
    async def fit(self, *args, **kwargs) -> Self:
        raise NotImplementedError(
            "The 'fit' method must be implemented in the subclass of ProceesorBase."
        )


class ArimaProcessor(Processor):
    def __init__(self, timeseries: np.ndarray, config: ArimaConfig) -> None:
        super().__init__(
            timeseries=timeseries,
            config=config,
        )

    @log_performance(log_args=["args", "kwargs"])
    async def fit(self, *args, **kwargs) -> Self:
        p = kwargs.get("p")
        d = kwargs.get("d")
        q = kwargs.get("q")

        if p is None or d is None or q is None:
            raise InvalidArimaParametersError(
                f"ARIMA parameters (p, d, q) must all be provided and non-None. "
                f"Provided values: p={p}, d={d}, q={q}"
            )

        timeseries = await run_in_background(self.executor, self.store.get)

        self.arima = ARIMA((p, d, q))
        self.arima = await run_in_background(self.executor, self.arima.fit, timeseries)

        return self


class AutoArimaProcessor(Processor):
    def __init__(self, timeseries: np.ndarray, config: AutoArimaConfig) -> None:
        super().__init__(
            timeseries=timeseries,
            config=config,
        )

    @log_performance(log_args=["args", "kwargs"])
    async def fit(self, *args, **kwargs) -> Self:
        timeseries = await run_in_background(self.executor, self.store.get)

        self.arima = AutoARIMA(
            error_action="raise", with_intercept=True, trace=1, max_order=None, **kwargs
        )
        self.arima = await run_in_background(self.executor, self.arima.fit, timeseries)

        return self
