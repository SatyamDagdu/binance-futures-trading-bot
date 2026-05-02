# Binance Futures Testnet Trading Bot

A clean, well-structured Python CLI application that places **MARKET**, **LIMIT**, and **STOP_MARKET** orders on the [Binance Futures Testnet (USDT-M)](https://testnet.binancefuture.com).

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper
│   ├── orders.py          # Order placement logic & formatting
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Rotating file + console logging
├── cli.py                 # CLI entry point (argparse)
├── logs/
│   └── trading_bot.log    # Auto-created on first run
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Click **"Log In with GitHub"** (no email signup required)
3. Navigate to **API Key** tab → click **"Generate Key"**
4. Copy your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
# Python 3.10+ recommended
pip install -r requirements.txt
```

### 3. Set Environment Variables

**Linux / macOS:**
```bash
export BINANCE_API_KEY=your_api_key_here
export BINANCE_API_SECRET=your_api_secret_here
```

**Windows (PowerShell):**
```powershell
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
```

> ⚠️ Never commit your API keys to version control.

---

## How to Run

### Market Order

```bash
# Buy 0.01 BTC at market price
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# Sell 0.1 ETH at market price
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.1
```

### Limit Order

```bash
# Sell 0.1 ETH at $3,200
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3200

# Buy 0.05 BTC at $60,000
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.05 --price 60000
```

### Stop-Market Order *(Bonus)*

```bash
# Buy 0.01 BTC when price hits $65,000 (stop trigger)
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 65000
```

### Skip Confirmation Prompt

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --no-confirm
```

### Verbose Debug Logging to Console

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --log-level DEBUG
```

---

## Example Output

```
────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.01
────────────────────────────────────────────────
  Proceed with this order? [y/N]: y

  Connecting to Binance Futures Testnet…
  Placing order…

────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────
  Order ID   : 3865432
  Status     : FILLED
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Orig Qty   : 0.01
  Exec Qty   : 0.01
  Avg Price  : 62345.10
  Client OID : testnet_abc123
────────────────────────────────────────────────
  ✓ Order placed successfully!
```

---

## Logging

All activity is logged to `logs/trading_bot.log` automatically. The file rotates at 5 MB and keeps 3 backups.

- **File log**: always `DEBUG` level (full API request/response details)
- **Console log**: configurable via `--log-level` (default: `INFO`)

Log format:
```
2025-05-02 10:14:01 | INFO     | bot.orders | Placing BUY MARKET order | symbol=BTCUSDT qty=0.01 ...
```

---

## CLI Reference

| Argument | Required | Description |
|---|---|---|
| `--symbol` / `-s` | ✅ | Trading pair (e.g. `BTCUSDT`) |
| `--side` | ✅ | `BUY` or `SELL` |
| `--type` / `-t` | ✅ | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity` / `-q` | ✅ | Order quantity in base asset |
| `--price` / `-p` | LIMIT only | Limit price |
| `--stop-price` | STOP_MARKET only | Stop trigger price |
| `--no-confirm` | ❌ | Skip confirmation prompt |
| `--log-level` | ❌ | `DEBUG` / `INFO` / `WARNING` / `ERROR` |

---

## Assumptions

- Uses **USDT-M Futures Testnet** only (`https://testnet.binancefuture.com`)
- LIMIT orders use **GTC** (Good-Till-Cancelled) time-in-force
- STOP_MARKET orders place a market order when `stopPrice` is triggered
- Credentials are loaded from environment variables (not CLI flags) for security
- No external dependencies beyond `requests` — no `python-binance` library needed

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing API credentials | Clear message with setup instructions, exits cleanly |
| Invalid CLI input | Validation error message, no order placed |
| Binance API error (e.g. insufficient balance) | Prints error code + message |
| Network failure / timeout | Descriptive error message |
| Unexpected errors | Full traceback logged to file; clean message on console |
