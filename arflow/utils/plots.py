from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import scipy.stats as stats

from arflow.logging_config import logger


def plot_residuals_histogram(
    residuals: np.ndarray,
    save_dir: Path,
    filename: str,
    title: str = "Distribution of Residuals",
) -> None:
    plt.figure(figsize=(10, 5))
    plt.hist(
        residuals,
        bins=30,
        edgecolor="black",
        color="steelblue",
        alpha=0.7,
        density=True,
    )

    x_range = np.linspace(residuals.min(), residuals.max(), 200)
    mu, sigma = residuals.mean(), residuals.std()
    plt.plot(
        x_range,
        stats.norm.pdf(x_range, mu, sigma),
        color="tomato",
        linewidth=2,
        label="Normal fit",
    )

    plt.xlabel("Residual")
    plt.ylabel("Density")
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.savefig(save_dir / filename)
    plt.close()
    logger.info(f"saved {save_dir / filename}")


def plot_qq(
    residuals: np.ndarray,
    save_dir: Path,
    filename: str,
    title: str = "Q-Q Plot of Residuals",
) -> None:
    plt.figure(figsize=(10, 5))
    (osm, osr), (slope, intercept, _) = stats.probplot(residuals, dist="norm")
    plt.scatter(osm, osr, color="steelblue", alpha=0.6, s=20)
    x_line = np.array([min(osm), max(osm)])
    plt.plot(x_line, slope * x_line + intercept, color="tomato", linewidth=2)
    plt.xlabel("Theoretical Quantiles")
    plt.ylabel("Sample Quantiles")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(save_dir / filename)
    plt.close()
    logger.info(f"saved {save_dir / filename}")
