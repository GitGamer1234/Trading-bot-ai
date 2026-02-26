# Binance Futures Testnet Trading Bot

A clean, modular Python trading bot that places **Market**, **Limit**, and **Stop-Market** orders on the Binance Futures USDT-M Testnet via a CLI interface.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper
│   ├── orders.py          # Order placement logic + output formatting
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Structured logging setup
├── cli.py                 # CLI entry point (argparse)
├── logs/
│   └── trading_bot.log    # Auto-created on first run
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Go to **API Key** tab → **Generate HMAC_SHA256 Key**
4. Copy your **API Key** and **Secret Key**

### 2. Clone & Install

```bash
git clone https://github.com/<your-username>/trading-bot.git
cd trading-bot
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set Credentials

**Option A — Environment variables (recommended)**

```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

**Option B — CLI flags**

```bash
python cli.py --api-key YOUR_KEY --api-secret YOUR_SECRET ...
```

---

## Usage

### Market Order

```bash
# BUY 0.001 BTC at market price
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# SELL 0.01 ETH at market price
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

### Limit Order

```bash
# SELL 0.001 BTC at $98,000
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98000

# BUY 0.5 ETH at $2,900
python cli.py --symbol ETHUSDT --side BUY --type LIMIT --quantity 0.5 --price 2900
```

### Stop-Market Order (Bonus)

```bash
# BUY 0.002 BTC when price drops to $94,000
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.002 --stop-price 94000
```

### Debug Logging

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-level DEBUG
```

---

## Sample Output

```
────────────────────────────────────────────────────
  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001

  ORDER RESPONSE
────────────────────────────────────────────────────
  Order ID   : 4294017841
  Status     : FILLED
  Exec Qty   : 0.001
  Avg Price  : 96142.30
  Client OID : testnet_abc123

  ✅  Order placed successfully!
────────────────────────────────────────────────────
```

---

## Logging

Logs are written to `logs/trading_bot.log` automatically. The log file rotates at 5 MB (keeps 3 backups).

- **Console** → INFO level and above
- **File** → DEBUG level and above (full request/response details)

---

## Validation & Error Handling

| Error Type         | Example                                    | Exit Code |
|--------------------|--------------------------------------------|-----------|
| Validation error   | `--side LONG` (invalid)                   | 2         |
| Binance API error  | Invalid symbol, insufficient balance       | 3         |
| Network error      | Connection refused, timeout                | 4         |
| Unexpected error   | Any uncaught exception                    | 5         |

---

## Assumptions

- Operates in **one-way position mode** (default on Binance Futures Testnet). If you have enabled hedge mode, add `positionSide=BOTH` or modify `_build_params` accordingly.
- Quantities are passed as-is; ensure they meet the symbol's `LOT_SIZE` filter (minimum 0.001 for BTCUSDT on testnet).
- `timeInForce` defaults to `GTC` (Good-Til-Cancelled) for Limit orders.
- No external libraries beyond `requests` are required — the bot uses Binance's REST API directly.

---

## Requirements

- Python 3.8+
- `requests>=2.31.0`
