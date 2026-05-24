from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from arflow.arima.processors import ArimaProcessor
from arflow.fastapi.types import ErrorBody, TimeSeries
from arflow.fastapi.utils.request import get_processor
from arflow.logging_config import logger
from arflow.utils.config_utils import load_app_configs
from arflow.utils.data import download_apple_stock_data
from arflow.utils.exceptions import ArflowError
from arflow.utils.multithreading import run_in_background

app_config = load_app_configs()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.download_executor = ThreadPoolExecutor(
        max_workers=app_config.download_max_workers,
    )

    data = await run_in_background(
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


@app.exception_handler(ArflowError)
async def arflow_error_handler(_request: Request, exc: ArflowError) -> JSONResponse:
    return JSONResponse(
        status_code=400, content=ErrorBody.from_exception(exc).model_dump(mode="json")
    )


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500, content=ErrorBody.from_exception(exc).model_dump(mode="json")
    )


@app.get("/")
async def read_root() -> dict[str, Any]:
    return {"Hello": "World"}


@app.get("/timeseries")
async def get_timeseries(request: Request) -> TimeSeries:
    processor = get_processor(request)
    return await processor.to_json()


@app.post("/timeseries/diff")
async def post_timeseries_diff(request: Request) -> TimeSeries:
    processor = get_processor(request)
    await processor.diff()
    return await processor.to_json()


@app.get("/timeseries/acf")
async def get_timeseries_acf(request: Request) -> TimeSeries:
    processor = get_processor(request)
    return await processor.acf()


@app.get("/timeseries/pacf")
async def get_timeseries_pacf(request: Request) -> TimeSeries:
    processor = get_processor(request)
    return await processor.pacf()


@app.post("/timeseries/fit")
async def post_fit_timeseries(
    request: Request, p: int, d: int, q: int
) -> dict[str, Any]:
    processor = get_processor(request)
    await processor.fit(p=p, d=d, q=q)
    return {"status": "fitted", "order": [p, d, q]}


@app.get("/timeseries/predict")
async def get_predict_timeseries(request: Request) -> TimeSeries:
    processor = get_processor(request)
    return await processor.predict()


@app.post("/timeseries/reset")
async def post_reset_timeseries(request: Request) -> TimeSeries:
    processor = get_processor(request)
    return await processor.reset()
