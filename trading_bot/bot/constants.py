"""Enumerated constants used across the trading bot."""

from enum import Enum


class OrderSide(str, Enum):
    """Order side: buy or sell."""

    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    """Supported order types."""

    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LIMIT = "STOP_LIMIT"


class TimeInForce(str, Enum):
    """Time-in-force policies for resting orders."""

    GTC = "GTC"
    IOC = "IOC"
    FOK = "FOK"
