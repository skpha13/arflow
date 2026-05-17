import random
from pathlib import Path

import numpy as np
import torch
import yaml

from arflow.constants import SEED
from arflow.types import YFinanceConfig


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
    config_path = Path(__file__).parent.parent / "configs" / "yfinance.yaml"

    with open(config_path, "r") as file:
        config_data = yaml.safe_load(file)

    return YFinanceConfig.model_validate(config_data)
