class LoggerNotInitialized(Exception):
    """Raised when logger is used before initialization."""
    pass

class InvalidLogValue(Exception):
    """Raised when any of stack/level/package has invalid value."""
    pass
