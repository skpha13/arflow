from enum import Enum

from fastapi import APIRouter, Request

from arflow.fastapi.types import DurbinLevinsonResponse, TimeSeries
from arflow.fastapi.utils.request import get_processor


def create_timeseries_router(
    prefix: str, tags: list[str | Enum], is_auto: bool = False
) -> APIRouter:
    router = APIRouter(
        prefix=prefix,
        tags=tags,
        responses={404: {"description": "Not found"}},
    )

    @router.get("/timeseries")
    async def get_timeseries(request: Request) -> TimeSeries:
        processor = get_processor(request, is_auto=is_auto)
        return await processor.to_json()

    @router.post("/timeseries/diff")
    async def post_timeseries_diff(request: Request) -> TimeSeries:
        processor = get_processor(request, is_auto=is_auto)
        await processor.diff()
        return await processor.to_json()

    @router.get("/timeseries/acf")
    async def get_timeseries_acf(request: Request) -> TimeSeries:
        processor = get_processor(request, is_auto=is_auto)
        return await processor.acf()

    @router.get("/timeseries/pacf")
    async def get_timeseries_pacf(request: Request) -> TimeSeries:
        processor = get_processor(request, is_auto=is_auto)
        return await processor.pacf()

    @router.post("/timeseries/reset")
    async def post_reset_timeseries(request: Request) -> TimeSeries:
        processor = get_processor(request, is_auto=is_auto)
        return await processor.reset()

    @router.get("/timeseries/predict")
    async def get_predict_timeseries(request: Request) -> TimeSeries:
        processor = get_processor(request, is_auto=is_auto)
        return await processor.predict()

    @router.get("/timeseries/ground_truth")
    async def get_ground_truth_timeseries(request: Request) -> TimeSeries:
        processor = get_processor(request, is_auto=is_auto)
        return processor.ground_truth()

    @router.get("/timeseries/durbin-levinson")
    async def get_durbin_levinson(request: Request) -> DurbinLevinsonResponse:
        processor = get_processor(request, is_auto=is_auto)
        return await processor.durbin_levinson()

    return router
