from pydantic import BaseModel


class TimeSeries(BaseModel):
    arr: list[int | float]
    dtype: str
    shape: list[int]
