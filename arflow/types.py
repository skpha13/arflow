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


class AppConfig(BaseModel):
    download_max_workers: int
