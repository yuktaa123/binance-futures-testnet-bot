"""High-level order placement built on top of BinanceFuturesClient."""

from typing import Any

from bot.client import BinanceFuturesClient
from bot.constants import OrderSide, OrderType, TimeInForce
from bot.logging_config import setup_logger
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = setup_logger(__name__)

STOP_ORDER_TYPE = "STOP"


class OrderManager:
    """Validates inputs and dispatches orders through BinanceFuturesClient."""

    def __init__(self, client: BinanceFuturesClient) -> None:
        """Bind the order manager to a Binance futures client."""
        self.client = client

    def place_market_order(
        self, symbol: str, side: str, quantity: float
    ) -> dict[str, Any]:
        """Place a MARKET order and return a normalized response dict."""
        sym = validate_symbol(symbol)
        sd = validate_side(side)
        qty = validate_quantity(quantity)
        params: dict[str, Any] = {
            "symbol": sym,
            "side": sd,
            "type": OrderType.MARKET.value,
            "quantity": qty,
        }
        logger.info(
            "Placing order: MARKET %s %s qty=%s", sd, sym, qty
        )
        response = self.client.place_order(**params)
        logger.info("Order response: %s", response)
        return self._parse_response(response, sym, sd, OrderType.MARKET.value)

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = TimeInForce.GTC.value,
    ) -> dict[str, Any]:
        """Place a LIMIT order and return a normalized response dict."""
        sym = validate_symbol(symbol)
        sd = validate_side(side)
        qty = validate_quantity(quantity)
        px = validate_price(price)
        tif = self._validate_tif(time_in_force)
        params: dict[str, Any] = {
            "symbol": sym,
            "side": sd,
            "type": OrderType.LIMIT.value,
            "quantity": qty,
            "price": px,
            "timeInForce": tif,
        }
        logger.info(
            "Placing order: LIMIT %s %s qty=%s price=%s tif=%s",
            sd, sym, qty, px, tif,
        )
        response = self.client.place_order(**params)
        logger.info("Order response: %s", response)
        return self._parse_response(response, sym, sd, OrderType.LIMIT.value)

    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
        time_in_force: str = TimeInForce.GTC.value,
    ) -> dict[str, Any]:
        """Place a STOP-LIMIT (Binance type='STOP') order and return its response."""
        sym = validate_symbol(symbol)
        sd = validate_side(side)
        qty = validate_quantity(quantity)
        px = validate_price(price)
        stop_px = validate_price(stop_price)
        tif = self._validate_tif(time_in_force)
        params: dict[str, Any] = {
            "symbol": sym,
            "side": sd,
            "type": STOP_ORDER_TYPE,
            "quantity": qty,
            "price": px,
            "stopPrice": stop_px,
            "timeInForce": tif,
        }
        logger.info(
            "Placing order: STOP_LIMIT %s %s qty=%s price=%s stop=%s tif=%s",
            sd, sym, qty, px, stop_px, tif,
        )
        response = self.client.place_order(**params)
        logger.info("Order response: %s", response)
        return self._parse_response(
            response, sym, sd, OrderType.STOP_LIMIT.value
        )

    @staticmethod
    def _validate_tif(time_in_force: str) -> str:
        """Validate a time-in-force value against the TimeInForce enum."""
        from bot.exceptions import ValidationError

        if not isinstance(time_in_force, str):
            raise ValidationError("Time-in-force must be a string.")
        normalized = time_in_force.strip().upper()
        valid = {member.value for member in TimeInForce}
        if normalized not in valid:
            raise ValidationError(
                f"Time-in-force must be one of {sorted(valid)}, got: {time_in_force!r}."
            )
        return normalized

    @staticmethod
    def _parse_response(
        response: dict[str, Any],
        symbol: str,
        side: str,
        order_type: str,
    ) -> dict[str, Any]:
        """Project the Binance order response onto a stable, minimal shape."""
        avg_price = response.get("avgPrice")
        if avg_price in (None, "", "0", "0.00", "0.00000000"):
            avg_price = "N/A"
        return {
            "orderId": response.get("orderId") or response.get("algoId"),
            "status": response.get("status") or response.get("algoStatus"),
            "executedQty": response.get("executedQty") or response.get("quantity"),
            "avgPrice": avg_price,
            "symbol": symbol,
            "side": side,
            "type": order_type,
        }

    def validate_order_type_input(self, order_type: str) -> str:
        """Public re-export of order-type validation for CLI use."""
        return validate_order_type(order_type)
