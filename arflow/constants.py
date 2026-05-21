from pathlib import Path

DATA_DIR: Path = Path(__file__).parent.parent / "data"
CONFIGS_FOLDER: Path = Path(__file__).parent.parent / "configs"
APPLE_STOCK_DIR: Path = DATA_DIR / "apple"
APPLE_STOCK_PATH: Path = APPLE_STOCK_DIR / "stock.npy"
PLOTS_DIR: Path = Path(__file__).parent.parent / "plots"

SEED: int = 42
