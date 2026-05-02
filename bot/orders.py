"""
orders.py – Order placement logic.
Sits between the CLI and the raw BinanceClient.
"""

import logging
from typing import Optional

from .client import BinanceClient, BinanceClientError

logger = logging.getLogger(__name__)


def _build_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    """Construct the parameter dict for the Binance order endpoint."""
    params = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }

    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = "GTC"   # Good-Till-Cancelled

    elif order_type == "STOP_MARKET":
        # Bonus: Stop-Market (triggers a market order when stopPrice is hit)
        params["stopPrice"] = stop_price
        # STOP_MARKET does not require a price field

    return params


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    """
    Place an order and return the full API response dict.
    Raises BinanceClientError on API-level errors,
    ConnectionError / TimeoutError on network issues.
    """
    params = _build_order_params(symbol, side, order_type, quantity, price, stop_price)

    logger.info(
        "Placing %s %s order | symbol=%s qty=%s price=%s stop_price=%s",
        side, order_type, symbol, quantity, price, stop_price,
    )

    try:
        response = client.new_order(**params)
    except BinanceClientError as exc:
        logger.error("Order rejected by Binance: code=%s msg=%s", exc.code, exc.message)
        raise
    except (ConnectionError, TimeoutError) as exc:
        logger.error("Network error while placing order: %s", exc)
        raise

    logger.info(
        "Order accepted | orderId=%s status=%s executedQty=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
    )
    return response


def format_order_summary(params: dict) -> str:
    """Return a human-readable summary of what is about to be sent."""
    lines = [
        "─" * 48,
        "  ORDER REQUEST SUMMARY",
        "─" * 48,
        f"  Symbol     : {params['symbol']}",
        f"  Side       : {params['side']}",
        f"  Type       : {params['order_type']}",
        f"  Quantity   : {params['quantity']}",
    ]
    if params.get("price"):
        lines.append(f"  Price      : {params['price']}")
    if params.get("stop_price"):
        lines.append(f"  Stop Price : {params['stop_price']}")
    lines.append("─" * 48)
    return "\n".join(lines)


def format_order_response(response: dict) -> str:
    """Return a human-readable summary of the order response."""
    lines = [
        "─" * 48,
        "  ORDER RESPONSE",
        "─" * 48,
        f"  Order ID   : {response.get('orderId', 'N/A')}",
        f"  Status     : {response.get('status', 'N/A')}",
        f"  Symbol     : {response.get('symbol', 'N/A')}",
        f"  Side       : {response.get('side', 'N/A')}",
        f"  Type       : {response.get('type', 'N/A')}",
        f"  Orig Qty   : {response.get('origQty', 'N/A')}",
        f"  Exec Qty   : {response.get('executedQty', 'N/A')}",
        f"  Avg Price  : {response.get('avgPrice', 'N/A')}",
        f"  Client OID : {response.get('clientOrderId', 'N/A')}",
        "─" * 48,
    ]
    return "\n".join(lines)
