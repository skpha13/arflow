import numpy as np
import scipy.stats as stats


def check_normality(residuals: np.ndarray) -> tuple[float, float]:
    w, p = stats.shapiro(residuals)
    return float(w), float(p)
