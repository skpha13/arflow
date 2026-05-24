from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor
from typing import Self

import numpy as np
from pmdarima.arima import ARIMA
from statsmodels.tsa.statespace.tools import diff
from statsmodels.tsa.stattools import acf, pacf

from arflow.arima.store import ArimaStore
from arflow.fastapi.types import TimeSeries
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

        self.arima: ARIMA | None = None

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

    @abstractmethod
    async def fit(self, *args, **kwargs) -> Self:
        raise NotImplementedError(
            "The 'fit' method must be implemented in the subclass of ProceesorBase."
        )

    @abstractmethod
    async def predict(self) -> TimeSeries:
        raise NotImplementedError(
            "The 'predict' method must be implemented in the subclass of ProceesorBase."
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

    @log_performance()
    async def predict(self) -> TimeSeries:
        if self.arima is None:
            raise ArimaNotFittedError(
                "ARIMA model has not been fitted. "
                "Please call 'fit' before calling 'predict'."
            )

        prediction = await run_in_background(
            self.executor, self.arima.predict, n_periods=self.store.n_periods
        )
        prediction = np.asarray(prediction).squeeze()

        return TimeSeries.from_array(prediction)


class AutoArimaProcessor(Processor):
    def __init__(self, timeseries: np.ndarray, config: AutoArimaConfig) -> None:
        super().__init__(
            timeseries=timeseries,
            config=config,
        )

    async def fit(self, *args, **kwargs) -> Self:
        raise NotImplementedError(
            "The 'fit' method must be implemented in the subclass of ProceesorBase."
        )

    async def predict(self) -> TimeSeries:
        raise NotImplementedError(
            "The 'predict' method must be implemented in the subclass of ProceesorBase."
        )
