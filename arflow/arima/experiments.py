import matplotlib.pyplot as plt
import numpy as np
from statsmodels.tsa.statespace.tools import diff
from statsmodels.tsa.stattools import acf, pacf

from arflow.constants import PLOTS_DIR
from arflow.utils.config_utils import load_yfinance_config
from arflow.utils.data import download_apple_stock_data

ARIMA_PLOT_DIR = PLOTS_DIR / "arima"
ARIMA_PLOT_DIR.mkdir(parents=True, exist_ok=True)


def plot_time_series(time_series: np.ndarray, filename: str) -> None:
    plt.figure(figsize=(10, 5))
    plt.plot(range(len(time_series)), time_series)
    plt.xlabel("Time")
    plt.ylabel("Close Price")
    plt.title("Stock Return Close Price")
    plt.savefig(ARIMA_PLOT_DIR / filename)


def plot_acf(time_series: np.ndarray, filename: str) -> None:
    acf_data = acf(time_series)

    plt.figure(figsize=(10, 5))
    plt.stem(range(len(acf_data)), acf_data)
    plt.xlabel("Lag")
    plt.ylabel("Autocorrelation")
    plt.title("Autocorrelation Function (ACF)")
    plt.savefig(ARIMA_PLOT_DIR / filename)


def plot_pacf(time_series: np.ndarray, filename: str) -> None:
    pacf_data = pacf(time_series)

    plt.figure(figsize=(10, 5))
    plt.stem(range(len(pacf_data)), pacf_data)
    plt.xlabel("Lag")
    plt.ylabel("Autocorrelation")
    plt.title("Partial Autocorrelation Function (PACF)")
    plt.savefig(ARIMA_PLOT_DIR / filename)


def main():
    config = load_yfinance_config()
    returns = download_apple_stock_data(config=config)

    plot_pacf(returns, "pacf.pdf")
    plot_pacf(diff(returns), "diff-pacf.pdf")

    plot_time_series(returns, "timeseries.pdf")
    plot_acf(returns, "acf.pdf")
    plot_acf(diff(returns), "diff-acf.pdf")


if __name__ == "__main__":
    main()
