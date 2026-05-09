"""Thin wrapper around python-binance's futures client (testnet only)."""

import os
from typing import Any, Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from dotenv import load_dotenv
from requests.exceptions import RequestException

from bot.exceptions import APIError
from bot.logging_config import setup_logger

logger = setup_logger(__name__)

TESTNET_FUTURES_URL = "https://testnet.binancefuture.com/fapi"


class BinanceFuturesClient:
    """Client for Binance USDT-M Futures Testnet."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
    ) -> None:
        """Initialize the Binance futures testnet client."""
        load_dotenv()
        resolved_key = api_key or os.getenv("API_KEY")
        resolved_secret = api_secret or os.getenv("API_SECRET")
        if not resolved_key or not resolved_secret:
            raise APIError(
                "Missing API credentials: set API_KEY and API_SECRET in .env "
                "or pass them explicitly."
            )
        self._client = Client(resolved_key, resolved_secret, testnet=True)
        self._client.FUTURES_URL = TESTNET_FUTURES_URL
        logger.info("Initialized BinanceFuturesClient (testnet=True).")

    def get_account_info(self) -> dict[str, Any]:
        """Return futures account information for the authenticated user."""
        logger.info("Fetching futures account info.")
        try:
            response = self._client.futures_account()
        except (BinanceAPIException, BinanceOrderException, RequestException) as exc:
            logger.error("get_account_info failed: %s", exc)
            raise APIError(str(exc)) from exc
        logger.debug("Account info response: %s", response)
        return response

    def get_symbol_price(self, symbol: str) -> dict[str, Any]:
        """Return the latest ticker price for the given symbol."""
        logger.info("Fetching symbol price for %s.", symbol)
        try:
            response = self._client.futures_symbol_ticker(symbol=symbol)
        except (BinanceAPIException, BinanceOrderException, RequestException) as exc:
            logger.error("get_symbol_price failed for %s: %s", symbol, exc)
            raise APIError(str(exc)) from exc
        logger.debug("Symbol ticker response: %s", response)
        return response

    def place_order(self, **params: Any) -> dict[str, Any]:
        """Submit a futures order with the given Binance API parameters."""
        logger.info("Placing futures order with params: %s", params)
        try:
            response = self._client.futures_create_order(**params)
        except (BinanceAPIException, BinanceOrderException, RequestException) as exc:
            logger.error("place_order failed: %s", exc)
            raise APIError(str(exc)) from exc
        logger.debug("Place order response: %s", response)
        return response

    def get_order_status(self, symbol: str, order_id: int) -> dict[str, Any]:
        """Return current status for a single order on the given symbol."""
        logger.info("Fetching order status: symbol=%s, orderId=%s.", symbol, order_id)
        try:
            response = self._client.futures_get_order(symbol=symbol, orderId=order_id)
        except (BinanceAPIException, BinanceOrderException, RequestException) as exc:
            logger.error(
                "get_order_status failed for %s/%s: %s", symbol, order_id, exc
            )
            raise APIError(str(exc)) from exc
        logger.debug("Order status response: %s", response)
        return response
