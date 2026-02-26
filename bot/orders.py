"""Order placement logic — builds Binance API params and calls client."""
from __future__ import annotations

from .client import BinanceClient
from .logging_config import setup_logging
from .validators import validate_all

logger = setup_logging()


def _build_params(validated: dict) -> dict:
    """Translate validated internal dict to Binance REST API params."""
    params: dict = {
        "symbol": validated["symbol"],
        "side": validated["side"],
        "type": validated["order_type"],
        "quantity": validated["quantity"],
    }

    order_type = validated["order_type"]

    if order_type == "LIMIT":
        params["price"] = validated["price"]
        params["timeInForce"] = "GTC"

    elif order_type == "STOP_MARKET":
        params["stopPrice"] = validated["stop_price"]

    return params


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float | str,
    price: float | str | None = None,
    stop_price: float | str | None = None,
) -> dict:
    """
    Validate inputs, build request params, and submit the order.

    Returns the raw Binance API response dict on success.
    Raises ValidationError, BinanceAPIError, ConnectionError, or TimeoutError.
    """
    validated = validate_all(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )

    params = _build_params(validated)
    logger.debug("Prepared order params: %s", params)

    return client.place_order(**params)


def print_order_summary(params: dict, response: dict, success: bool = True) -> None:
    """Pretty-print the order request summary and response details."""
    divider = "─" * 52

    print(f"\n{divider}")
    print("  ORDER REQUEST SUMMARY")
    print(divider)
    print(f"  Symbol     : {params.get('symbol')}")
    print(f"  Side       : {params.get('side')}")
    print(f"  Type       : {params.get('type')}")
    print(f"  Quantity   : {params.get('quantity')}")
    if "price" in params:
        print(f"  Price      : {params['price']}")
    if "stopPrice" in params:
        print(f"  Stop Price : {params['stopPrice']}")

    print(f"\n  ORDER RESPONSE")
    print(divider)
    if success:
        print(f"  Order ID   : {response.get('orderId')}")
        print(f"  Status     : {response.get('status')}")
        print(f"  Exec Qty   : {response.get('executedQty', 'N/A')}")
        print(f"  Avg Price  : {response.get('avgPrice', 'N/A')}")
        print(f"  Client OID : {response.get('clientOrderId', 'N/A')}")
        print(f"\n  ✅  Order placed successfully!")
    else:
        print(f"  ❌  Order FAILED")
        print(f"  Error Code : {response.get('code')}")
        print(f"  Message    : {response.get('msg')}")

    print(f"{divider}\n")
