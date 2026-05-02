"""
client.py – Low-level Binance Futures Testnet REST client.
All HTTP communication lives here; no business logic.
"""

import time
import hmac
import hashlib
import logging
import requests
from urllib.parse import urlencode

logger = logging.getLogger(__name__)

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error response."""
    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceClient:
    """Thin wrapper around Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str, base_url: str = TESTNET_BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret.encode()
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _sign(self, params: dict) -> dict:
        """Append a HMAC-SHA256 signature to *params* (mutates and returns it)."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret,
            query_string.encode(),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, path: str, signed: bool = False, **kwargs) -> dict:
        """Execute an HTTP request and return the parsed JSON response."""
        url = f"{self.base_url}{path}"
        params = kwargs.pop("params", {})

        if signed:
            params = self._sign(params)

        logger.debug("REQUEST  %s %s  params=%s", method.upper(), path, params)

        try:
            response = self.session.request(
                method,
                url,
                params=params if method.upper() == "GET" else None,
                data=params if method.upper() == "POST" else None,
                timeout=10,
                **kwargs,
            )
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network failure: %s", exc)
            raise ConnectionError(f"Could not reach {self.base_url}. Check your internet connection.") from exc
        except requests.exceptions.Timeout as exc:
            logger.error("Request timed out: %s", exc)
            raise TimeoutError("The request to Binance timed out.") from exc

        logger.debug("RESPONSE %s %s", response.status_code, response.text[:500])

        try:
            data = response.json()
        except ValueError:
            logger.error("Non-JSON response: %s", response.text[:200])
            raise RuntimeError(f"Unexpected non-JSON response (HTTP {response.status_code}).")

        if isinstance(data, dict) and "code" in data and data["code"] != 200:
            raise BinanceClientError(data["code"], data.get("msg", "Unknown error"))

        return data

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------

    def get_exchange_info(self) -> dict:
        """Fetch exchange info (useful for symbol validation)."""
        return self._request("GET", "/fapi/v1/exchangeInfo")

    def new_order(self, **params) -> dict:
        """Place a new futures order. All order parameters passed as kwargs."""
        return self._request("POST", "/fapi/v1/order", signed=True, params=params)

    def get_order(self, symbol: str, order_id: int) -> dict:
        """Query an existing order by orderId."""
        return self._request(
            "GET", "/fapi/v1/order", signed=True,
            params={"symbol": symbol, "orderId": order_id},
        )

    def cancel_order(self, symbol: str, order_id: int) -> dict:
        """Cancel an open order."""
        return self._request(
            "DELETE", "/fapi/v1/order", signed=True,
            params={"symbol": symbol, "orderId": order_id},
        )

    def ping(self) -> bool:
        """Return True if the testnet is reachable."""
        try:
            self._request("GET", "/fapi/v1/ping")
            return True
        except Exception:
            return False
