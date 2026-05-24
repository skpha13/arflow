from fastapi import Request

from arflow.fastapi.routers.shared import create_timeseries_router
from arflow.fastapi.types import ArimaFitResponse, ArimaParams
from arflow.fastapi.utils.request import get_processor

router = create_timeseries_router(prefix="/arima", tags=["arima"])


@router.post("/timeseries/fit")
async def post_fit_timeseries(
    request: Request,
    arima_params: ArimaParams,
) -> ArimaFitResponse:
    processor = get_processor(request)
    await processor.fit(p=arima_params.p, d=arima_params.d, q=arima_params.q)
    return ArimaFitResponse(
        status="fitted",
        order=ArimaParams(
            p=arima_params.p,
            d=arima_params.d,
            q=arima_params.q,
        ),
    )
