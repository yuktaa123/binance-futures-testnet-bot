"""Command-line entry point for the Binance Futures Testnet trading bot."""

import argparse
import os
import sys
import traceback
from typing import Any, Optional

PACKAGE_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trading_bot")
if PACKAGE_ROOT not in sys.path:
    sys.path.insert(0, PACKAGE_ROOT)

from bot.client import BinanceFuturesClient  # noqa: E402
from bot.constants import OrderSide, OrderType  # noqa: E402
from bot.exceptions import APIError, ValidationError  # noqa: E402
from bot.logging_config import setup_logger  # noqa: E402
from bot.orders import OrderManager  # noqa: E402

logger = setup_logger("trading_bot.cli")

EPILOG = """\
Examples:
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
  python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 25000
  python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.01 --price 24000 --stop-price 24500
"""


def build_parser() -> argparse.ArgumentParser:
    """Construct the argparse parser for the trading bot CLI."""
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place orders on Binance USDT-M Futures Testnet.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT.")
    parser.add_argument(
        "--side",
        required=True,
        choices=[s.value for s in OrderSide],
        help="Order side: BUY or SELL.",
    )
    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",
        choices=[t.value for t in OrderType],
        help="Order type: MARKET, LIMIT, or STOP_LIMIT.",
    )
    parser.add_argument(
        "--quantity", required=True, type=float, help="Order quantity (base asset)."
    )
    parser.add_argument(
        "--price", type=float, default=None, help="Limit price (LIMIT, STOP_LIMIT)."
    )
    parser.add_argument(
        "--stop-price",
        type=float,
        default=None,
        dest="stop_price",
        help="Trigger price for STOP_LIMIT.",
    )
    return parser


def _enforce_conditional_args(args: argparse.Namespace) -> None:
    """Enforce that --price / --stop-price are present when required."""
    if args.order_type in (OrderType.LIMIT.value, OrderType.STOP_LIMIT.value):
        if args.price is None:
            raise ValidationError(
                f"--price is required for {args.order_type} orders."
            )
    if args.order_type == OrderType.STOP_LIMIT.value and args.stop_price is None:
        raise ValidationError("--stop-price is required for STOP_LIMIT orders.")


def _box(title: str, rows: list[tuple[str, Any]]) -> str:
    """Render a labeled box of key/value rows with === borders."""
    border = "=" * 60
    body_lines = [f"  {label:<14}: {value}" for label, value in rows if value is not None]
    return "\n".join([border, f"  {title}", border, *body_lines, border])


def _print_request(args: argparse.Namespace) -> None:
    """Print the formatted order-request box to stdout."""
    rows: list[tuple[str, Any]] = [
        ("Symbol", args.symbol),
        ("Side", args.side),
        ("Type", args.order_type),
        ("Quantity", args.quantity),
        ("Price", args.price),
        ("Stop Price", args.stop_price),
    ]
    print(_box("ORDER REQUEST", rows))


def _print_response(response: dict[str, Any]) -> None:
    """Print the formatted order-response box to stdout."""
    rows: list[tuple[str, Any]] = [
        ("Order ID", response.get("orderId")),
        ("Status", response.get("status")),
        ("Executed Qty", response.get("executedQty")),
        ("Avg Price", response.get("avgPrice")),
        ("Symbol", response.get("symbol")),
        ("Side", response.get("side")),
        ("Type", response.get("type")),
    ]
    print(_box("ORDER RESPONSE", rows))


def _dispatch(
    manager: OrderManager, args: argparse.Namespace
) -> dict[str, Any]:
    """Route the parsed CLI args to the appropriate OrderManager method."""
    if args.order_type == OrderType.MARKET.value:
        return manager.place_market_order(args.symbol, args.side, args.quantity)
    if args.order_type == OrderType.LIMIT.value:
        return manager.place_limit_order(
            args.symbol, args.side, args.quantity, args.price
        )
    return manager.place_stop_limit_order(
        args.symbol, args.side, args.quantity, args.price, args.stop_price
    )


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entry point — parse args, place the order, print results."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        _enforce_conditional_args(args)
        _print_request(args)
        client = BinanceFuturesClient()
        manager = OrderManager(client)
        response = _dispatch(manager, args)
        _print_response(response)
        print("✅ Order placed successfully")
        return 0
    except ValidationError as exc:
        print(f"❌ Invalid input: {exc}")
        return 1
    except APIError as exc:
        print(f"❌ Order failed: {exc}")
        return 1
    except Exception as exc:  # noqa: BLE001
        logger.error("Unexpected error: %s\n%s", exc, traceback.format_exc())
        print(f"❌ Unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
