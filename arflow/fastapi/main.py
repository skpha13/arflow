import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from typing import Any

import numpy as np
from fastapi import FastAPI, Request

from arflow.data import download_apple_stock_data
from arflow.fastapi.types import TimeSeries
from arflow.utils import load_app_configs, load_yfinance_config

arima_config = load_yfinance_config()
app_config = load_app_configs()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.download_executor = ThreadPoolExecutor(
        max_workers=app_config.download_max_workers,
    )
    yield
    app.state.download_executor.shutdown(wait=True)


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def read_root() -> dict[str, Any]:
    return {"Hello": "World"}


@app.get("/timeseries")
async def get_timeseries(request: Request) -> TimeSeries:
    loop = asyncio.get_running_loop()

    timeseries = await loop.run_in_executor(
        request.app.state.download_executor,
        download_apple_stock_data,
        arima_config,
    )
    timeseries = np.asarray(timeseries).squeeze()

    return TimeSeries(
        arr=timeseries.tolist(),
        dtype=str(timeseries.dtype),
        shape=list(timeseries.shape),
    )
