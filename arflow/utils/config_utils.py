import yaml

from arflow.constants import CONFIGS_FOLDER
from arflow.types import AppConfig, ArimaConfig, YFinanceConfig


def load_yfinance_config() -> YFinanceConfig:
    config_path = CONFIGS_FOLDER / "yfinance.yaml"

    with open(config_path, "r") as file:
        config_data = yaml.safe_load(file)

    return YFinanceConfig.model_validate(config_data)


def load_arima_configs() -> ArimaConfig:
    config_path = CONFIGS_FOLDER / "arima.yaml"

    with open(config_path, "r") as file:
        config_data = yaml.safe_load(file)

    return ArimaConfig.model_validate(config_data)


def load_app_configs() -> AppConfig:
    config_path = CONFIGS_FOLDER / "app.yaml"

    with open(config_path, "r") as file:
        config_data = yaml.safe_load(file)

    return AppConfig.model_validate(config_data)
