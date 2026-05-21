import numpy as np
from pydantic import BaseModel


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
