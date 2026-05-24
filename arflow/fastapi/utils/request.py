from typing import cast

from fastapi import HTTPException, Request

from arflow.arima.processors import ArimaProcessor


def get_processor(request: Request) -> ArimaProcessor:
    processor = getattr(request.app.state, "arima_processor", None)
    if processor is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "Timeseries processor is not available. "
                "The application may still be starting."
            ),
        )
    return cast(ArimaProcessor, processor)
