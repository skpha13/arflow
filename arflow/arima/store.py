import threading

import numpy as np


class ArimaStore:
    def __init__(self, data: np.ndarray, n_periods: int) -> None:
        self._lock = threading.Lock()
        self.n_periods = n_periods
        self.data = data[: -self.n_periods].copy()
        self.ground_truth = data[-self.n_periods :].copy()
        self.ground_truth.flags.writeable = False
        self.initial_data = self.data.copy()

    def get(self) -> np.ndarray:
        with self._lock:
            return self.data.copy()

    @property
    def get_ground_truth(self) -> np.ndarray:
        return self.ground_truth.copy()

    def update(self, arr: np.ndarray) -> None:
        with self._lock:
            self.data = arr.copy()

    def reset(self) -> None:
        with self._lock:
            self.data = self.initial_data.copy()
