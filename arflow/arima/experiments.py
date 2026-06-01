import matplotlib.pyplot as plt
import numpy as np
from pmdarima.arima import ARIMA, AutoARIMA
from statsmodels.tsa.statespace.tools import diff
from statsmodels.tsa.stattools import acf, pacf

from arflow.constants import PLOTS_DIR
from arflow.utils.config_utils import load_yfinance_config
from arflow.utils.data import download_apple_stock_data

ARIMA_PLOT_DIR = PLOTS_DIR / "arima"
ARIMA_PLOT_DIR.mkdir(parents=True, exist_ok=True)

N_TEST = 20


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


def fit_predict_arima(train: np.ndarray, p: int, d: int, q: int) -> np.ndarray:
    model = ARIMA((p, d, q))
    model = model.fit(train)
    return model.predict(n_periods=N_TEST)


def fit_predict_auto_arima(
    train: np.ndarray, max_p: int, max_d: int, max_q: int
) -> np.ndarray:
    model = AutoARIMA(
        max_p=max_p,
        max_d=max_d,
        max_q=max_q,
        error_action="raise",
        with_intercept=True,
        trace=1,
        max_order=None,
        stepwise=False,
        random=False,
    )
    model = model.fit(train)
    return model.predict(n_periods=N_TEST)


def plot_arima_forecast(
    ground_truth: np.ndarray,
    arima_pred: np.ndarray,
    filename: str,
) -> None:
    steps = range(1, N_TEST + 1)

    plt.figure(figsize=(12, 6))
    plt.plot(steps, ground_truth, label="Ground Truth", color="black", linewidth=2)
    plt.plot(steps, arima_pred, label="ARIMA(1,1,1)", color="steelblue", linestyle="--")
    plt.xlabel("Forecast Step")
    plt.ylabel("Value")
    plt.title("20-Step Forecast: ARIMA vs Ground Truth")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ARIMA_PLOT_DIR / filename)


def plot_forecast_comparison(
    ground_truth: np.ndarray,
    arima_pred: np.ndarray,
    auto_arima_pred: np.ndarray,
    filename: str,
) -> None:
    steps = range(1, N_TEST + 1)

    plt.figure(figsize=(12, 6))
    plt.plot(steps, ground_truth, label="Ground Truth", color="black", linewidth=2)
    plt.plot(steps, arima_pred, label="ARIMA(1,1,1)", color="steelblue", linestyle="--")
    plt.plot(
        steps, auto_arima_pred, label="AutoARIMA(5,2,5)", color="tomato", linestyle="--"
    )
    plt.xlabel("Forecast Step")
    plt.ylabel("Value")
    plt.title("20-Step Forecast: ARIMA vs AutoARIMA vs Ground Truth")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ARIMA_PLOT_DIR / filename)


def main():
    config = load_yfinance_config()
    returns = download_apple_stock_data(config=config)

    plot_pacf(returns, "pacf.pdf")
    plot_pacf(diff(returns), "diff-pacf.pdf")

    plot_time_series(returns, "timeseries.pdf")
    plot_acf(returns, "acf.pdf")
    plot_acf(diff(returns), "diff-acf.pdf")

    train, ground_truth = returns[:-N_TEST], returns[-N_TEST:]

    print("Fitting ARIMA(1, 1, 1)...")
    arima_pred = fit_predict_arima(train, p=1, d=1, q=1)
    print(f"ARIMA predictions: {arima_pred}")

    print("\nFitting AutoARIMA(max_p=5, max_d=2, max_q=5)...")
    auto_arima_pred = fit_predict_auto_arima(train, max_p=5, max_d=2, max_q=5)
    print(f"AutoARIMA predictions: {auto_arima_pred}")

    plot_arima_forecast(ground_truth, arima_pred, "arima_forecast.pdf")
    print(f"\nArima comparison plot saved to {ARIMA_PLOT_DIR / 'arima_forecast.pdf'}")

    plot_forecast_comparison(
        ground_truth, arima_pred, auto_arima_pred, "forecast_comparison.pdf"
    )
    print(f"\nComparison plot saved to {ARIMA_PLOT_DIR / 'forecast_comparison.pdf'}")


if __name__ == "__main__":
    main()
