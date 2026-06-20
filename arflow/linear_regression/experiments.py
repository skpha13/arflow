import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.formula.api import ols
from statsmodels.regression.linear_model import RegressionResultsWrapper
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor

from arflow.constants import PLOTS_DIR
from arflow.logging_config import log_performance, logger
from arflow.utils.plots import plot_qq, plot_residuals_histogram
from arflow.utils.stats import check_normality

LR_PLOT_DIR = PLOTS_DIR / "linear_regression"
LR_PLOT_DIR.mkdir(parents=True, exist_ok=True)

NUMERIC_COLS = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm"]
CATEGORICAL_COLS = ["species", "sex"]
TARGET = "body_mass_g"
FORMULA = (
    f"{TARGET} ~ bill_length_mm + bill_depth_mm",
    " + flipper_length_mm + C(species) + C(sex)",
)


@log_performance()
def load_penguins_data() -> pd.DataFrame:
    raw = sm.datasets.get_rdataset("penguins", "palmerpenguins").data
    keep_cols = NUMERIC_COLS + CATEGORICAL_COLS + [TARGET]
    data = raw.dropna(subset=keep_cols).copy()
    data["sex"] = data["sex"].str.capitalize()
    return data[keep_cols].reset_index(drop=True)


@log_performance()
def run_ols_regression(data: pd.DataFrame) -> RegressionResultsWrapper:
    model = ols(FORMULA, data=data).fit()
    return model


@log_performance()
def compute_vif(model: RegressionResultsWrapper) -> pd.DataFrame:
    exog = model.model.exog
    names = model.model.exog_names
    rows = [
        {"feature": name, "vif": variance_inflation_factor(exog, i)}
        for i, name in enumerate(names)
        if name != "Intercept"
    ]
    return pd.DataFrame(rows)


@log_performance()
def check_homoscedasticity(model: RegressionResultsWrapper) -> tuple[float, float]:
    lm_stat, lm_p, _, _ = het_breuschpagan(model.resid, model.model.exog)
    return float(lm_stat), float(lm_p)


def plot_correlation_matrix(data: pd.DataFrame, filename: str) -> None:
    cols = NUMERIC_COLS + [TARGET]
    corr = data[cols].corr()

    fig, ax = plt.subplots(figsize=(8, 7))
    im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    fig.colorbar(im, ax=ax)

    ax.set_xticks(range(len(cols)))
    ax.set_yticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=45, ha="right")
    ax.set_yticklabels(cols)

    for i in range(len(cols)):
        for j in range(len(cols)):
            ax.text(
                j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=9
            )

    ax.set_title("Numeric Feature Correlation Matrix (Penguins)")
    plt.tight_layout()
    plt.savefig(LR_PLOT_DIR / filename)
    plt.close()
    logger.info(f"saved {LR_PLOT_DIR / filename}")


def plot_residuals_vs_fitted(model: RegressionResultsWrapper, filename: str) -> None:
    fitted = model.fittedvalues
    residuals = model.resid

    plt.figure(figsize=(10, 5))
    plt.scatter(fitted, residuals, color="steelblue", alpha=0.5, s=20)
    plt.axhline(0, color="tomato", linewidth=1.5, linestyle="--")
    plt.xlabel("Fitted Values")
    plt.ylabel("Residuals")
    plt.title("Residuals vs Fitted Values")
    plt.tight_layout()
    plt.savefig(LR_PLOT_DIR / filename)
    plt.close()
    logger.info(f"saved {LR_PLOT_DIR / filename}")


def plot_scale_location(model: RegressionResultsWrapper, filename: str) -> None:
    fitted = model.fittedvalues
    influence = model.get_influence()
    sqrt_abs_resid = np.sqrt(np.abs(influence.resid_studentized_internal))

    plt.figure(figsize=(10, 5))
    plt.scatter(fitted, sqrt_abs_resid, color="steelblue", alpha=0.5, s=20)
    plt.xlabel("Fitted Values")
    plt.ylabel("Standardized Residuals")
    plt.title("Scale-Location Plot")
    plt.tight_layout()
    plt.savefig(LR_PLOT_DIR / filename)
    plt.close()
    logger.info(f"saved {LR_PLOT_DIR / filename}")


def plot_coefficients(model: RegressionResultsWrapper, filename: str) -> None:
    coef = model.params.drop("Intercept")
    ci = model.conf_int().drop("Intercept")
    err_low = coef - ci[0]
    err_high = ci[1] - coef

    colors = [
        "tomato" if p < 0.05 else "steelblue" for p in model.pvalues.drop("Intercept")
    ]

    plt.figure(figsize=(10, 5))
    plt.barh(
        coef.index,
        coef.values,
        xerr=[err_low.values, err_high.values],
        color=colors,
        alpha=0.7,
        capsize=4,
    )
    plt.axvline(0, color="black", linewidth=1, linestyle="--")
    plt.xlabel("Coefficient Value")
    plt.title("OLS Coefficients with 95% CI (red = p < 0.05)")
    plt.tight_layout()
    plt.savefig(LR_PLOT_DIR / filename)
    plt.close()
    logger.info(f"saved {LR_PLOT_DIR / filename}")


def main() -> None:
    data = load_penguins_data()
    logger.info(f"penguins dataset: n={len(data)}, formula={FORMULA!r}")

    plot_correlation_matrix(data, "correlation_matrix.pdf")

    model = run_ols_regression(data)
    logger.info(f"OLS summary:\n{model.summary()}")

    anova_table = anova_lm(model, typ=2)
    logger.info(f"ANOVA type II:\n{anova_table.to_string()}")

    logger.info(
        f"goodness-of-fit: R^2={model.rsquared:.4f}  adj-R^2={model.rsquared_adj:.4f}"
        f"  F={model.fvalue:.4f}  F-p={model.f_pvalue:.6f}"
        f"  AIC={model.aic:.2f}  BIC={model.bic:.2f}"
    )

    residuals = model.resid.values
    w_stat, normality_p = check_normality(residuals)
    logger.info(f"shapiro-wilk: W={w_stat:.4f}  p={normality_p:.6f}")
    if normality_p < 0.05:
        logger.warning(f"normality violated (p={normality_p:.6f})")

    lm_stat, bp_p = check_homoscedasticity(model)
    logger.info(f"breusch-pagan: LM={lm_stat:.4f}  p={bp_p:.6f}")
    if bp_p < 0.05:
        logger.warning(f"homoscedasticity violated (p={bp_p:.6f})")

    vif_df = compute_vif(model)
    logger.info(f"VIF:\n{vif_df.to_string(index=False)}")
    high_vif = vif_df[vif_df["vif"] > 10]
    if not high_vif.empty:
        logger.warning(
            f"high multicollinearity (VIF > 10):\n{high_vif.to_string(index=False)}"
        )

    plot_residuals_vs_fitted(model, "residuals_vs_fitted.pdf")
    plot_residuals_histogram(
        residuals, LR_PLOT_DIR, "residuals_hist.pdf", "Distribution of OLS Residuals"
    )
    plot_qq(residuals, LR_PLOT_DIR, "qq_plot.pdf", "Q-Q Plot of OLS Residuals")
    plot_scale_location(model, "scale_location.pdf")
    plot_coefficients(model, "coefficients.pdf")


if __name__ == "__main__":
    main()
