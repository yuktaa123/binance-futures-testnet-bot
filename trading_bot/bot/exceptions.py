"""Custom exception types for the trading bot."""


class TradingBotError(Exception):
    """Base exception for all trading bot errors."""


class ValidationError(TradingBotError):
    """Raised when user-supplied input fails validation."""


class APIError(TradingBotError):
    """Raised when an upstream Binance API call fails."""
