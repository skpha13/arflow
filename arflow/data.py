import numpy as np
import yfinance as yf

from arflow.constants import APPLE_STOCK_DIR, APPLE_STOCK_PATH
from arflow.logging_config import log_performance, logger
from arflow.types import YFinanceConfig


@log_performance(log_args=["config"])
def download_apple_stock_data(config: YFinanceConfig) -> np.ndarray:
    if APPLE_STOCK_PATH.exists():
        return np.load(APPLE_STOCK_PATH)

    apple_data = yf.download(
        tickers=config.ticker,
        start=config.start,
        end=config.end,
        keepna=config.keepna,
        rounding=config.rounding,
        threads=config.threads,
        timeout=config.timeout,
    )

    close_prices = apple_data.get("Close")
    if close_prices is None:
        raise RuntimeError(
            "The downloaded data does not contain a 'Close' price column. "
            "Please check the ticker symbol or the data source."
        )

    APPLE_STOCK_DIR.mkdir(parents=True, exist_ok=True)
    with open(APPLE_STOCK_PATH, "wb") as file:
        np.save(file=file, arr=close_prices)

    logger.info(f"Apple close price data saved to: {APPLE_STOCK_PATH}")

    return close_prices
