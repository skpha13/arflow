class ArflowError(Exception):
    """Base class for application-level errors."""


class InvalidArimaParametersError(ArflowError):
    """Raised when ARIMA (p, d, q) parameters are invalid or missing."""


class ArimaNotFittedError(ArflowError):
    """Raised when predict is called before the model has been fitted."""
