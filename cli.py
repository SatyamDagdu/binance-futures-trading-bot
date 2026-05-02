#!/usr/bin/env python3
"""
cli.py – Command-line entry point for the Binance Futures Testnet trading bot.

Usage examples:
  python cli.py --symbol BTCUSDT --side BUY  --type MARKET --quantity 0.01
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT  --quantity 0.1  --price 3000
  python cli.py --symbol BTCUSDT --side BUY  --type STOP_MARKET --quantity 0.01 --stop-price 60000
"""

import argparse
import logging
import os
import sys

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logging
from bot.orders import format_order_response, format_order_summary, place_order
from bot.validators import validate_all

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
#  Helpers
# ──────────────────────────────────────────────

def _get_credentials() -> tuple[str, str]:
    """
    Load API credentials from environment variables.
    Exits with a clear message if they are missing.
    """
    api_key = os.environ.get("BINANCE_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        print(
            "\n[ERROR] Missing API credentials.\n"
            "Set these environment variables before running:\n\n"
            "  export BINANCE_API_KEY=<your_testnet_key>\n"
            "  export BINANCE_API_SECRET=<your_testnet_secret>\n\n"
            "Get credentials at: https://testnet.binancefuture.com\n"
        )
        sys.exit(1)

    return api_key, api_secret


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market buy:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  Limit sell:
    python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3000

  Stop-Market buy (bonus):
    python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 60000
        """,
    )

    parser.add_argument(
        "--symbol", "-s",
        required=True,
        metavar="SYMBOL",
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        metavar="SIDE",
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", "-t",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET", "market", "limit", "stop_market"],
        metavar="TYPE",
        help="Order type: MARKET | LIMIT | STOP_MARKET",
    )
    parser.add_argument(
        "--quantity", "-q",
        required=True,
        metavar="QTY",
        help="Order quantity (base asset units)",
    )
    parser.add_argument(
        "--price", "-p",
        default=None,
        metavar="PRICE",
        help="Limit price (required for LIMIT orders)",
    )
    parser.add_argument(
        "--stop-price",
        default=None,
        metavar="STOP_PRICE",
        help="Stop trigger price (required for STOP_MARKET orders)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Console log verbosity (default: INFO). File always captures DEBUG.",
    )
    parser.add_argument(
        "--no-confirm",
        action="store_true",
        help="Skip the confirmation prompt and place the order immediately.",
    )

    return parser


# ──────────────────────────────────────────────
#  Main
# ──────────────────────────────────────────────

def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()

    # 1. Set up logging (file + console)
    setup_logging(level=args.log_level)
    logger.info("=== Trading Bot started ===")

    # 2. Validate inputs
    try:
        validated = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValueError as exc:
        print(f"\n[VALIDATION ERROR] {exc}\n")
        logger.error("Validation failed: %s", exc)
        return 1

    # 3. Print order summary
    print(format_order_summary(validated))

    # 4. Confirm (unless --no-confirm)
    if not args.no_confirm:
        answer = input("  Proceed with this order? [y/N]: ").strip().lower()
        if answer not in ("y", "yes"):
            print("  Order cancelled by user.")
            logger.info("Order cancelled by user at confirmation prompt.")
            return 0

    # 5. Load credentials and create client
    api_key, api_secret = _get_credentials()
    client = BinanceClient(api_key=api_key, api_secret=api_secret)

    # 6. Connectivity check
    print("\n  Connecting to Binance Futures Testnet…")
    if not client.ping():
        print("[ERROR] Cannot reach testnet. Check your internet connection.")
        logger.error("Ping to testnet failed.")
        return 1

    # 7. Place the order
    print("  Placing order…\n")
    try:
        response = place_order(
            client=client,
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated.get("price"),
            stop_price=validated.get("stop_price"),
        )
    except BinanceClientError as exc:
        print(f"\n[ORDER FAILED] Binance rejected the order.\n  Code   : {exc.code}\n  Reason : {exc.message}\n")
        logger.error("Order failed: %s", exc)
        return 1
    except (ConnectionError, TimeoutError) as exc:
        print(f"\n[ORDER FAILED] Network error: {exc}\n")
        logger.error("Network error: %s", exc)
        return 1
    except Exception as exc:
        print(f"\n[ORDER FAILED] Unexpected error: {exc}\n")
        logger.exception("Unexpected error during order placement.")
        return 1

    # 8. Print response
    print(format_order_response(response))
    print("  ✓ Order placed successfully!\n")
    logger.info("=== Trading Bot finished successfully ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
