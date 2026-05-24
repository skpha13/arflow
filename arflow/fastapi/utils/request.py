from typing import cast

from fastapi import HTTPException, Request

from arflow.arima.processors import ArimaProcessor, AutoArimaProcessor, Processor


def get_processor(request: Request, is_auto: bool = False) -> Processor:
    attr_name = "arima_processor" if not is_auto else "auto_arima_processor"
    processor = getattr(request.app.state, attr_name, None)
    if processor is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "Timeseries processor is not available. "
                "The application may still be starting."
            ),
        )
    if not is_auto:
        return cast(ArimaProcessor, processor)

    return cast(AutoArimaProcessor, processor)
