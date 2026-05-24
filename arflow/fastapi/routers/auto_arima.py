from fastapi import Request

from arflow.fastapi.routers.shared import create_timeseries_router
from arflow.fastapi.types import ArimaFitResponse, ArimaParams
from arflow.fastapi.utils.request import get_processor

router = create_timeseries_router(
    prefix="/auto_arima",
    tags=["auto_arima"],
    is_auto=True,
)


@router.post("/timeseries/fit")
async def post_fit_timeseries(request: Request) -> ArimaFitResponse:
    processor = get_processor(request, is_auto=True)
    await processor.fit()
    return ArimaFitResponse(
        status="fitted",
        order=ArimaParams(p=0, d=0, q=0),
    )
