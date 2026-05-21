import random

import numpy as np
import torch
import yaml

from arflow.constants import CONFIGS_FOLDER, SEED
from arflow.types import AppConfig, YFinanceConfig


def set_seeds(seed: int | None = None) -> None:
    """Set random seeds for reproducibility."""
    seed = seed if seed is not None else SEED

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)

        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def load_yfinance_config() -> YFinanceConfig:
    config_path = CONFIGS_FOLDER / "yfinance.yaml"

    with open(config_path, "r") as file:
        config_data = yaml.safe_load(file)

    return YFinanceConfig.model_validate(config_data)


def load_app_configs() -> AppConfig:
    config_path = CONFIGS_FOLDER / "app.yaml"

    with open(config_path, "r") as file:
        config_data = yaml.safe_load(file)

    return AppConfig.model_validate(config_data)
