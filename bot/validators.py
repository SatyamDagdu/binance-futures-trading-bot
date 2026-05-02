"""
validators.py – Input validation for CLI arguments.
All validation raises ValueError with a clear human-readable message.
"""

from decimal import Decimal, InvalidOperation
from typing import Optional


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}   # STOP_MARKET = stop-limit bonus
VALID_BONUS_TYPES = {"STOP_MARKET"}


def validate_symbol(symbol: str) -> str:
    """Return uppercased symbol or raise ValueError."""
    symbol = symbol.strip().upper()
    if not symbol.isalnum():
        raise ValueError(
            f"Invalid symbol '{symbol}'. Must contain only letters and digits (e.g. BTCUSDT)."
        )
    if len(symbol) < 3 or len(symbol) > 20:
        raise ValueError(
            f"Symbol '{symbol}' looks wrong. Expected something like BTCUSDT."
        )
    return symbol


def validate_side(side: str) -> str:
    """Return uppercased side or raise ValueError."""
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    """Return uppercased order type or raise ValueError."""
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return order_type


def validate_quantity(quantity: str) -> str:
    """Return quantity as string (Binance expects string) or raise ValueError."""
    try:
        qty = Decimal(str(quantity))
    except InvalidOperation:
        raise ValueError(f"Invalid quantity '{quantity}'. Must be a positive number.")
    if qty <= 0:
        raise ValueError(f"Quantity must be greater than zero, got {quantity}.")
    return str(qty)


def validate_price(price: Optional[str], order_type: str) -> Optional[str]:
    """
    Validate price for order types that require it.
    Returns price as string, or None for MARKET orders.
    """
    if order_type == "MARKET":
        if price is not None:
            # Warn but don't fail – just ignore the price for market orders
            pass
        return None

    if price is None or str(price).strip() == "":
        raise ValueError(
            f"A price is required for {order_type} orders. "
            "Pass --price <value>."
        )
    try:
        p = Decimal(str(price))
    except InvalidOperation:
        raise ValueError(f"Invalid price '{price}'. Must be a positive number.")
    if p <= 0:
        raise ValueError(f"Price must be greater than zero, got {price}.")
    return str(p)


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[str]:
    """
    Validate stop price for STOP_MARKET orders (bonus feature).
    """
    if order_type != "STOP_MARKET":
        return None
    if stop_price is None or str(stop_price).strip() == "":
        raise ValueError(
            "A stop price is required for STOP_MARKET orders. "
            "Pass --stop-price <value>."
        )
    try:
        sp = Decimal(str(stop_price))
    except InvalidOperation:
        raise ValueError(f"Invalid stop price '{stop_price}'. Must be a positive number.")
    if sp <= 0:
        raise ValueError(f"Stop price must be greater than zero, got {stop_price}.")
    return str(sp)


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    """
    Run all validators and return a clean dict of validated fields.
    Raises ValueError on first validation failure.
    """
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, order_type.upper()),
        "stop_price": validate_stop_price(stop_price, order_type.upper()),
    }
