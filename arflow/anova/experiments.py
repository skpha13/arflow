import json
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.stats as stats
import statsmodels.api as sm
from statsmodels.formula.api import ols
from statsmodels.regression.linear_model import RegressionResultsWrapper
from statsmodels.stats.anova import anova_lm

from arflow.constants import PLOTS_DIR, SEED
from arflow.logging_config import log_performance, logger

ANOVA_PLOT_DIR = PLOTS_DIR / "anova"
ANOVA_PLOT_DIR.mkdir(parents=True, exist_ok=True)

N_PERMUTATIONS = 10_000


@log_performance()
def load_penguins_data() -> pd.DataFrame:
    raw = sm.datasets.get_rdataset("penguins", "palmerpenguins").data
    data = raw.dropna(subset=["sex", "species", "body_mass_g"]).copy()
    data["sex"] = data["sex"].str.capitalize()
    return data.reset_index(drop=True)


@log_performance()
def bartlett_test_custom(groups: list[np.ndarray]) -> tuple[float, float]:
    k = len(groups)
    ni = np.array([len(g) for g in groups])
    si2 = np.array([np.var(g, ddof=1) for g in groups])
    fi = ni - 1
    F = fi.sum()

    sp2 = (fi * si2).sum() / F
    M = F * np.log(sp2) - (fi * np.log(si2)).sum()
    c = 1 + (1 / (3 * (k - 1))) * ((1 / fi).sum() - 1 / F)
    B = M / c

    p_value = stats.chi2.sf(B, df=k - 1)
    return float(B), float(p_value)


def check_normality(residuals: np.ndarray) -> tuple[float, float]:
    w, p = stats.shapiro(residuals)
    return float(w), float(p)


@log_performance()
def run_two_way_anova(
    data: pd.DataFrame,
) -> tuple[RegressionResultsWrapper, pd.DataFrame]:
    model = ols("body_mass_g ~ C(sex) * C(species)", data=data).fit()
    table = anova_lm(model, typ=2)
    return model, table


@log_performance(log_args=["factor"])
def post_hoc_ttests(data: pd.DataFrame, factor: str) -> pd.DataFrame:
    levels = sorted(data[factor].unique())
    pairs = list(combinations(levels, 2))
    n_comparisons = len(pairs)

    rows = []
    for a, b in pairs:
        g1 = data.loc[data[factor] == a, "body_mass_g"].values
        g2 = data.loc[data[factor] == b, "body_mass_g"].values
        t, p = stats.ttest_ind(g1, g2, equal_var=False)
        rows.append(
            {
                "group_a": a,
                "group_b": b,
                "t_stat": round(t, 4),
                "p_raw": round(p, 6),
                "p_bonferroni": round(min(p * n_comparisons, 1.0), 6),
            }
        )

    return pd.DataFrame(rows)


@log_performance(log_args=["n_permutations"])
def permutation_test(
    group1: np.ndarray,
    group2: np.ndarray,
    n_permutations: int = N_PERMUTATIONS,
) -> tuple[float, float, np.ndarray]:
    observed_diff = np.mean(group1) - np.mean(group2)
    combined = np.concatenate([group1, group2])
    n1 = len(group1)

    rng = np.random.default_rng(SEED)
    perm_diffs = np.empty(n_permutations)
    for i in range(n_permutations):
        perm = rng.permutation(combined)
        perm_diffs[i] = np.mean(perm[:n1]) - np.mean(perm[n1:])

    p_value = float(np.mean(np.abs(perm_diffs) >= np.abs(observed_diff)))
    return float(observed_diff), p_value, perm_diffs


def plot_boxplots(data: pd.DataFrame, filename: str) -> None:
    species_order = ["Adelie", "Chinstrap", "Gentoo"]
    sex_order = ["Female", "Male"]
    colors = {"Female": "steelblue", "Male": "tomato"}

    _, ax = plt.subplots(figsize=(12, 6))
    width = 0.35
    x = np.arange(len(species_order))

    for i, sex in enumerate(sex_order):
        subset = data[data["sex"] == sex]
        group_data = [
            subset.loc[subset["species"] == sp, "body_mass_g"].values
            for sp in species_order
        ]
        positions = x + (i - 0.5) * width
        bp = ax.boxplot(
            group_data,
            positions=positions,
            widths=width * 0.9,
            patch_artist=True,
            medianprops={"color": "black", "linewidth": 2},
        )
        for patch in bp["boxes"]:
            patch.set_facecolor(colors[sex])
            patch.set_alpha(0.7)

    ax.set_xticks(x)
    ax.set_xticklabels(species_order)
    ax.set_xlabel("Species")
    ax.set_ylabel("Body Mass (g)")
    ax.set_title("Penguin Body Mass by Species and Sex")

    handles = [
        plt.Rectangle((0, 0), 1, 1, facecolor=colors[s], alpha=0.7) for s in sex_order
    ]
    ax.legend(handles, sex_order, title="Sex")

    plt.tight_layout()
    plt.savefig(ANOVA_PLOT_DIR / filename)
    plt.close()
    logger.info(f"saved {ANOVA_PLOT_DIR / filename}")


def plot_interaction(data: pd.DataFrame, filename: str) -> None:
    means = data.groupby(["species", "sex"])["body_mass_g"].mean().reset_index()
    species_order = ["Adelie", "Chinstrap", "Gentoo"]
    colors = {"Female": "steelblue", "Male": "tomato"}

    plt.figure(figsize=(10, 5))
    for sex, grp in means.groupby("sex"):
        grp_sorted = grp.set_index("species").reindex(species_order).reset_index()
        plt.plot(
            grp_sorted["species"],
            grp_sorted["body_mass_g"],
            marker="o",
            label=sex,
            color=colors[str(sex)],
        )

    plt.xlabel("Species")
    plt.ylabel("Mean Body Mass (g)")
    plt.title("Interaction Plot: Mean Body Mass by Species x Sex")
    plt.legend(title="Sex")
    plt.tight_layout()
    plt.savefig(ANOVA_PLOT_DIR / filename)
    plt.close()
    logger.info(f"saved {ANOVA_PLOT_DIR / filename}")


def plot_residuals_histogram(residuals: np.ndarray, filename: str) -> None:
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
    plt.title("Distribution of ANOVA Residuals")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ANOVA_PLOT_DIR / filename)
    plt.close()
    logger.info(f"saved {ANOVA_PLOT_DIR / filename}")


def plot_qq(residuals: np.ndarray, filename: str) -> None:
    plt.figure(figsize=(10, 5))
    (osm, osr), (slope, intercept, _) = stats.probplot(residuals, dist="norm")
    plt.scatter(osm, osr, color="steelblue", alpha=0.6, s=20)
    x_line = np.array([min(osm), max(osm)])
    plt.plot(x_line, slope * x_line + intercept, color="tomato", linewidth=2)
    plt.xlabel("Theoretical Quantiles")
    plt.ylabel("Sample Quantiles")
    plt.title("Q-Q Plot of ANOVA Residuals")
    plt.tight_layout()
    plt.savefig(ANOVA_PLOT_DIR / filename)
    plt.close()
    logger.info(f"saved {ANOVA_PLOT_DIR / filename}")


def plot_permutation_distribution(
    perm_diffs: np.ndarray,
    observed_diff: float,
    filename: str,
) -> None:
    plt.figure(figsize=(10, 5))
    plt.hist(
        perm_diffs,
        bins=50,
        edgecolor="black",
        color="steelblue",
        alpha=0.7,
        density=True,
    )
    plt.axvline(
        observed_diff,
        color="tomato",
        linewidth=2,
        linestyle="--",
        label=f"Observed diff = {observed_diff:.1f} g",
    )
    plt.axvline(-observed_diff, color="tomato", linewidth=2, linestyle=":")
    plt.xlabel("Mean Difference (g)")
    plt.ylabel("Density")
    plt.title("Permutation Distribution: Adelie Male vs Adelie Female")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ANOVA_PLOT_DIR / filename)
    plt.close()
    logger.info(f"saved {ANOVA_PLOT_DIR / filename}")


def main() -> None:
    data = load_penguins_data()
    cells_grouped = {
        f"({k[0]}, {k[1]})": v.item()
        for k, v in dict(data.groupby(["species", "sex"]).size()).items()
    }
    logger.info(
        f"penguins dataset: n={len(data)}, "
        f"\ncells={json.dumps(cells_grouped, indent=4)}"
    )

    plot_boxplots(data, "boxplots.pdf")
    plot_interaction(data, "interaction.pdf")

    model, anova_table = run_two_way_anova(data)
    logger.info(f"two-way ANOVA (type II):\n{anova_table.to_string()}")

    residuals = model.resid.values
    w_stat, normality_p = check_normality(residuals)
    logger.info(f"shapiro-wilk: W={w_stat:.4f} p={normality_p:.6f}")
    if normality_p < 0.05:
        logger.warning(
            f"normality violated (p={normality_p:.6f}), running Kruskal-Wallis"
        )
        for factor in ["species", "sex"]:
            level_groups = [
                data.loc[data[factor] == lvl, "body_mass_g"].values
                for lvl in data[factor].unique()
            ]
            h, kw_p = stats.kruskal(*level_groups)
            logger.info(f"kruskal-wallis {factor}: H={h:.4f} p={kw_p:.6f}")

    groups_6 = [
        data.loc[(data["species"] == sp) & (data["sex"] == sx), "body_mass_g"].values
        for sp in ["Adelie", "Chinstrap", "Gentoo"]
        for sx in ["Female", "Male"]
    ]
    B_custom, p_custom = bartlett_test_custom(groups_6)
    B_scipy, p_scipy = stats.bartlett(*groups_6)
    logger.info(
        f"bartlett (6 cells) custom: B={B_custom:.6f} p={p_custom:.6f}"
        f" | scipy: B={B_scipy:.6f} p={p_scipy:.6f}"
    )
    if p_scipy < 0.05:
        logger.warning(f"variance homogeneity violated (p={p_scipy:.6f})")

    plot_residuals_histogram(residuals, "residuals_hist.pdf")
    plot_qq(residuals, "qq_plot.pdf")

    species_posthoc = post_hoc_ttests(data, "species")
    logger.info(
        f"post-hoc species (Bonferroni):\n{species_posthoc.to_string(index=False)}"
    )

    sex_posthoc = post_hoc_ttests(data, "sex")
    logger.info(f"post-hoc sex (Bonferroni):\n{sex_posthoc.to_string(index=False)}")

    adelie_male = data.loc[
        (data["species"] == "Adelie") & (data["sex"] == "Male"), "body_mass_g"
    ].values
    adelie_female = data.loc[
        (data["species"] == "Adelie") & (data["sex"] == "Female"), "body_mass_g"
    ].values

    obs_diff, perm_p, perm_diffs = permutation_test(adelie_male, adelie_female)
    t_stat_ref, t_p_ref = stats.ttest_ind(adelie_male, adelie_female, equal_var=False)
    logger.info(
        f"adelie male vs female: obs_diff={obs_diff:.2f} g | t-test t={t_stat_ref:.4f} "
        f"p={t_p_ref:.6f} | permutation p={perm_p:.6f} (n={N_PERMUTATIONS})"
    )

    plot_permutation_distribution(perm_diffs, obs_diff, "permutation_dist.pdf")


if __name__ == "__main__":
    main()
