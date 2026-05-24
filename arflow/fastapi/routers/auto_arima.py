from typing import cast

from fastapi import Request

from arflow.arima.processors import AutoArimaProcessor
from arflow.fastapi.routers.shared import create_timeseries_router
from arflow.fastapi.types import ArimaParams, AutoArimaFitResponse, AutoArimaParams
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
    processor = cast(AutoArimaProcessor, get_processor(request, is_auto=True))

    await processor.fit(**auto_arima_params.model_dump())

    model = getattr(processor.arima, "model_", None)
    best_fit_order = getattr(model, "order", (-1, -1, -1))

    return AutoArimaFitResponse(
        status="fitted",
        params=ArimaParams(
            p=best_fit_order[0],
            d=best_fit_order[1],
            q=best_fit_order[2],
        ),
    )
