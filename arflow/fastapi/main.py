import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from typing import Any, cast

from fastapi import FastAPI, Request

from arflow.arima.processors import ArimaProcessor
from arflow.fastapi.types import TimeSeries
from arflow.utils.config_utils import load_app_configs
from arflow.utils.data import download_apple_stock_data

app_config = load_app_configs()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.download_executor = ThreadPoolExecutor(
        max_workers=app_config.download_max_workers,
    )

    loop = asyncio.get_running_loop()
    data = await loop.run_in_executor(
        app.state.download_executor,
        download_apple_stock_data,
        app_config.yfinance,
    )

    app.state.arima_processor = ArimaProcessor(
        timeseries=data,
        config=app_config.arima,
    )

    yield

    app.state.download_executor.shutdown(wait=True)


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def read_root() -> dict[str, Any]:
    return {"Hello": "World"}


@app.get("/timeseries")
async def get_timeseries(request: Request) -> TimeSeries:
    processor = cast(ArimaProcessor, request.app.state.arima_processor)
    return await processor.to_json()
