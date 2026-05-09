"""Input validation helpers for the trading bot CLI."""

from bot.constants import OrderSide, OrderType
from bot.exceptions import ValidationError


def validate_symbol(symbol: str) -> str:
    """Validate that a symbol is uppercase alphanumeric and ends with USDT."""
    if not isinstance(symbol, str) or not symbol:
        raise ValidationError("Symbol must be a non-empty string.")
    normalized = symbol.strip().upper()
    if not normalized.isalnum():
        raise ValidationError(
            f"Symbol must be alphanumeric, got: {symbol!r}."
        )
    if not normalized.endswith("USDT"):
        raise ValidationError(
            f"Symbol must end with 'USDT' (USDT-M futures), got: {symbol!r}."
        )
    return normalized


def validate_side(side: str) -> str:
    """Validate that side is BUY or SELL (case-insensitive)."""
    if not isinstance(side, str) or not side:
        raise ValidationError("Side must be a non-empty string.")
    normalized = side.strip().upper()
    valid = {member.value for member in OrderSide}
    if normalized not in valid:
        raise ValidationError(
            f"Side must be one of {sorted(valid)}, got: {side!r}."
        )
    return normalized


def validate_order_type(order_type: str) -> str:
    """Validate that order type is MARKET, LIMIT, or STOP_LIMIT."""
    if not isinstance(order_type, str) or not order_type:
        raise ValidationError("Order type must be a non-empty string.")
    normalized = order_type.strip().upper()
    valid = {member.value for member in OrderType}
    if normalized not in valid:
        raise ValidationError(
            f"Order type must be one of {sorted(valid)}, got: {order_type!r}."
        )
    return normalized


def validate_quantity(quantity: float) -> float:
    """Validate that quantity is a positive float."""
    try:
        value = float(quantity)
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            f"Quantity must be a number, got: {quantity!r}."
        ) from exc
    if value <= 0:
        raise ValidationError(
            f"Quantity must be greater than 0, got: {value}."
        )
    return value


def validate_price(price: float) -> float:
    """Validate that price is a positive float."""
    try:
        value = float(price)
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            f"Price must be a number, got: {price!r}."
        ) from exc
    if value <= 0:
        raise ValidationError(
            f"Price must be greater than 0, got: {value}."
        )
    return value
