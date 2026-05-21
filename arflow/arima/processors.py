from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor
from typing import Self

import numpy as np
from pmdarima.arima import ARIMA
from statsmodels.tsa.statespace.tools import diff
from statsmodels.tsa.stattools import acf, pacf

from arflow.arima.store import ArimaStore
from arflow.fastapi.types import TimeSeries
from arflow.types import ArimaConfig
from arflow.utils.multithreading import run_in_background


class ProceesorBase(ABC):
    def __init__(
        self, timeseries: np.ndarray, n_periods: int, max_workers: int = 4
    ) -> None:
        self.store = ArimaStore(data=timeseries, k=n_periods)
        self.executor = ThreadPoolExecutor(
            max_workers=max_workers,
        )

    async def to_json(self) -> TimeSeries:
        arr = await run_in_background(self.executor, self.store.get)
        arr = np.asarray(arr).squeeze()

        return TimeSeries.from_array(arr)

    async def diff(self) -> Self:
        arr = await run_in_background(self.executor, self.store.get)
        diff_arr = await run_in_background(self.executor, diff, arr)
        self.store.update(arr=diff_arr)

        return self

    async def acf(self) -> TimeSeries:
        arr = await run_in_background(self.executor, self.store.get)
        acf_arr = await run_in_background(self.executor, acf, arr)
        acf_arr = np.asarray(acf_arr).squeeze()

        return TimeSeries.from_array(acf_arr)

    async def pacf(self) -> TimeSeries:
        arr = await run_in_background(self.executor, self.store.get)
        pacf_arr = await run_in_background(self.executor, pacf, arr)
        pacf_arr = np.asarray(pacf_arr).squeeze()

        return TimeSeries.from_array(pacf_arr)

    def ground_truth(self) -> TimeSeries:
        gt = self.store.ground_truth

        return TimeSeries.from_array(gt)

    @abstractmethod
    def fit(self) -> Self:
        raise NotImplementedError(
            "The 'fit' method must be implemented in the subclass of ProceesorBase."
        )

    @abstractmethod
    def predict(self) -> TimeSeries:
        raise NotImplementedError(
            "The 'predict' method must be implemented in the subclass of ProceesorBase."
        )


class ArimaProcessor(ProceesorBase):
    def __init__(self, timeseries: np.ndarray, config: ArimaConfig) -> None:
        super().__init__(
            timeseries=timeseries,
            n_periods=config.n_periods,
            max_workers=config.max_workers,
        )

        self.config = config
        self.arima: ARIMA | None = None

    def fit(self) -> Self:
        return self

    def predict(self) -> TimeSeries:
        assert self.arima is not None, (
            "ARIMA model has not been fitted. "
            "Please call 'fit' before calling 'predict'."
        )

        return TimeSeries.from_array(self.store.get())


class PmdarimaProcessor(ProceesorBase):
    pass
