import datetime
import os

from pydantic import BaseModel


class YFinanceConfig(BaseModel):
    ticker: str
    start: str | datetime.date
    end: str | datetime.date
    keepna: bool = False
    rounding: bool = False
    threads: int = os.cpu_count() or 4
    timeout: float = 30.0


class ArimaSharedConfig(BaseModel):
    n_periods: int
    max_workers: int


class ArimaConfig(ArimaSharedConfig):
    pass


class AutoArimaConfig(ArimaSharedConfig):
    pass


class AppConfig(BaseModel):
    arima: ArimaConfig
    auto_arima: AutoArimaConfig
    yfinance: YFinanceConfig

    download_max_workers: int
    cors_allow_origins: list[str] = ["http://localhost:5173"]
