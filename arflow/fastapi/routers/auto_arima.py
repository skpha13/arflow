from fastapi import Request

from arflow.fastapi.routers.shared import create_timeseries_router
from arflow.fastapi.types import AutoArimaFitResponse, AutoArimaParams
from arflow.fastapi.utils.request import get_processor

router = create_timeseries_router(
    prefix="/auto_arima",
    tags=["auto_arima"],
    is_auto=True,
)


@router.post("/timeseries/fit")
async def post_fit_timeseries(
    request: Request, auto_arima_params: AutoArimaParams
) -> AutoArimaFitResponse:
    processor = get_processor(request, is_auto=True)

    await processor.fit(**auto_arima_params.model_dump())

    return AutoArimaFitResponse(
        status="fitted",
        params=auto_arima_params,
    )
