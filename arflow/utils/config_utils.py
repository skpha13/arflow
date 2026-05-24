from typing import Any, cast

import yaml

from arflow.constants import CONFIGS_FOLDER
from arflow.logging_config import logger
from arflow.types import AppConfig, ArimaConfig, AutoArimaConfig, YFinanceConfig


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


def load_auto_arima_configs() -> AutoArimaConfig:
    config_path = CONFIGS_FOLDER / "auto_arima.yaml"

    with open(config_path, "r") as file:
        config_data = yaml.safe_load(file)

    return AutoArimaConfig.model_validate(config_data)


def load_app_configs() -> AppConfig:
    config_path = CONFIGS_FOLDER / "app.yaml"

    with open(config_path, "r") as file:
        config_data = yaml.safe_load(file)

    arima_shared = cast(dict[str, Any], config_data.pop("arima_shared", {}))
    config_data["arima"] = {**arima_shared, **config_data["arima"]}
    config_data["auto_arima"] = {**arima_shared, **config_data["auto_arima"]}

    logger.debug(f"Loaded config: {config_data}")

    return AppConfig.model_validate(config_data)
