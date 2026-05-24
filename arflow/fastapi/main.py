from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from arflow.arima.processors import ArimaProcessor, AutoArimaProcessor
from arflow.fastapi.routers import arima, auto_arima
from arflow.fastapi.types import ErrorBody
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
    app.state.auto_arima_processor = AutoArimaProcessor(
        timeseries=data,
        config=app_config.auto_arima,
    )

    yield

    app.state.download_executor.shutdown(wait=True)


app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=app_config.cors_allow_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(arima.router)
app.include_router(auto_arima.router)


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
