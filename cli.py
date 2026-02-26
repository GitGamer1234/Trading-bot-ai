#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet trading bot.

Usage examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000

  # Stop-Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 85000

  # Override credentials via flags (default: env vars BINANCE_API_KEY / BINANCE_API_SECRET)
  python cli.py --api-key KEY --api-secret SECRET --symbol ETHUSDT --side BUY --type MARKET --quantity 0.01
"""
from __future__ import annotations

import argparse
import os
import sys

from bot.client import BinanceAPIError, BinanceClient
from bot.logging_config import setup_logging
from bot.orders import place_order, print_order_summary
from bot.validators import ValidationError

logger = setup_logging()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet – Simple Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # Credentials (fall back to env vars)
    parser.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY"),
        help="Binance API key (default: $BINANCE_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET"),
        help="Binance API secret (default: $BINANCE_API_SECRET env var)",
    )

    # Order params
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        type=str.upper,
        help="Order side",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        type=str.upper,
        help="Order type",
    )
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", type=float, default=None, help="Limit price (required for LIMIT orders)")
    parser.add_argument("--stop-price", type=float, default=None, dest="stop_price", help="Stop price (required for STOP_MARKET orders)")

    # Optional
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity (default: INFO)",
    )

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    # Re-initialise logger with chosen level
    setup_logging(args.log_level)

    # --- Credentials check ---
    if not args.api_key or not args.api_secret:
        print(
            "❌  API credentials missing.\n"
            "    Set BINANCE_API_KEY and BINANCE_API_SECRET environment variables,\n"
            "    or pass --api-key and --api-secret flags.",
            file=sys.stderr,
        )
        logger.error("Missing API credentials — aborting.")
        return 1

    client = BinanceClient(api_key=args.api_key, api_secret=args.api_secret)

    # Optional: quick connectivity check
    try:
        server_time = client.get_server_time()
        logger.debug("Connected to Binance Futures Testnet. Server time: %s ms", server_time)
    except Exception as exc:
        print(f"❌  Could not reach Binance Futures Testnet: {exc}", file=sys.stderr)
        logger.error("Connectivity check failed: %s", exc)
        return 1

    # --- Place the order ---
    try:
        response = place_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )

        # Build a summary of what we sent (mirrors _build_params logic)
        sent_params = {
            "symbol": args.symbol.upper(),
            "side": args.side.upper(),
            "type": args.order_type.upper(),
            "quantity": args.quantity,
        }
        if args.price is not None:
            sent_params["price"] = args.price
        if args.stop_price is not None:
            sent_params["stopPrice"] = args.stop_price

        print_order_summary(sent_params, response, success=True)
        return 0

    except ValidationError as exc:
        print(f"❌  Validation error: {exc}", file=sys.stderr)
        logger.error("Validation error: %s", exc)
        return 2

    except BinanceAPIError as exc:
        print(f"❌  Binance API error [{exc.code}]: {exc.message}", file=sys.stderr)
        logger.error("BinanceAPIError code=%s message=%s", exc.code, exc.message)
        return 3

    except (ConnectionError, TimeoutError) as exc:
        print(f"❌  Network error: {exc}", file=sys.stderr)
        logger.error("Network error: %s", exc)
        return 4

    except Exception as exc:
        print(f"❌  Unexpected error: {exc}", file=sys.stderr)
        logger.exception("Unexpected error during order placement")
        return 5


if __name__ == "__main__":
    sys.exit(main())
