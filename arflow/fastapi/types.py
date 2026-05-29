import traceback
from typing import Literal

import numpy as np
from pydantic import BaseModel

FitStatus = Literal["fitted", "unfit"]


class TimeSeries(BaseModel):
    arr: list[int | float]
    dtype: str
    shape: list[int]

    @classmethod
    def from_array(cls, arr: np.ndarray) -> "TimeSeries":
        arr = np.asarray(arr).squeeze()

        return cls(
            arr=arr.tolist(),
            dtype=str(arr.dtype),
            shape=list(arr.shape),
        )


class ArimaParams(BaseModel):
    p: int
    d: int
    q: int


class ArimaFitResponse(BaseModel):
    status: FitStatus
    params: ArimaParams


class AutoArimaParams(BaseModel):
    max_p: int = 5
    max_d: int = 2
    max_q: int = 5

    maxiter: int = 50
    stepwise: bool = False
    random: bool = False


class AutoArimaFitResponse(BaseModel):
    status: FitStatus
    params: ArimaParams


class DurbinLevinsonResponse(BaseModel):
    lags: list[int]
    durbin_levinson: list[float]
    statsmodels_pacf: list[float]
    difference: list[float]


class ErrorBody(BaseModel):
    error: str
    message: str
    traceback: str

    @classmethod
    def from_exception(cls, exc: Exception) -> "ErrorBody":
        error = type(exc).__name__
        message = str(exc)
        traceback_msg = "".join(
            traceback.format_exception(type(exc), exc, exc.__traceback__)
        )

        return ErrorBody(
            error=error,
            message=message,
            traceback=traceback_msg,
        )
