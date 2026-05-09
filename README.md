# Binance Futures Testnet Trading Bot

A simple, runnable Python CLI for placing orders on the Binance USDT-M Futures
Testnet. The bot wraps `python-binance`, validates input rigorously, logs every
request/response, and prints clean, human-readable summaries.

## Features

- USDT-M Futures Testnet only (never touches real Binance).
- MARKET, LIMIT, and STOP_LIMIT order types.
- BUY / SELL sides with input normalization.
- Strict input validation with clear error messages.
- Rotating file logging plus console logging.
- Structured CLI with argparse, including in-help examples.
- Clean separation: client (`BinanceFuturesClient`) ↔ orchestrator (`OrderManager`) ↔ CLI.
- Type hints on every function, no magic strings (enums in `bot/constants.py`).

## Project Structure

```
binance-futures-testnet-bot/
├── trading_bot/
│   └── bot/
│       ├── __init__.py
│       ├── client.py            # Binance Futures Testnet client wrapper
│       ├── orders.py            # Order orchestration (validation + dispatch)
│       ├── validators.py        # Input validators
│       ├── logging_config.py    # Rotating file + console logger
│       ├── exceptions.py        # TradingBotError / ValidationError / APIError
│       └── constants.py         # OrderSide, OrderType, TimeInForce enums
├── cli.py                       # CLI entry point
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd binance-futures-testnet-bot
   ```

2. **Create a virtual environment**
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate          # macOS / Linux
   # .venv\Scripts\activate           # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Register on the Binance Futures Testnet**
   Sign up at https://testnet.binancefuture.com.

5. **Generate API keys**
   On the testnet site, open the API Key tab at the bottom of the page and
   click "Generate" to get a testnet API key and secret.

6. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and fill in your testnet credentials:
   ```
   API_KEY=your_testnet_api_key_here
   API_SECRET=your_testnet_api_secret_here
   ```

## Usage

All commands are run from the project root.

**Market order — buy 0.01 BTC at the current market price:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Limit order — buy 0.01 BTC at a fixed price of 25,000 USDT:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 25000
```

**Stop-limit order — sell 0.01 BTC at 24,000 USDT once the price falls to 24,500 USDT:**
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.01 --price 24000 --stop-price 24500
```

The CLI prints a formatted `ORDER REQUEST` box with the parameters before
sending, and an `ORDER RESPONSE` box with `orderId`, `status`, `executedQty`,
and `avgPrice` after the order is accepted.

## Logging

- **Location:** `logs/trading_bot.log` (created automatically on first run).
- **Rotation:** Each log file is capped at **5 MB**, with **3 backup files**
  (`trading_bot.log.1`, `trading_bot.log.2`, `trading_bot.log.3`) retained.
- **File level:** `DEBUG` — captures full request parameters and full API
  responses, suitable for after-the-fact debugging.
- **Console level:** `INFO` — high-level status messages only, so the CLI
  output stays readable.
- **Format:**
  ```
  %(asctime)s | %(levelname)-8s | %(name)s | %(message)s
  ```

## Assumptions

- **Quantity step sizes are not enforced.** The user is responsible for passing
  a quantity that respects each symbol's `LOT_SIZE` filter; otherwise the
  Binance API will reject the order.
- **Single account, no portfolio management.** The bot places one order per
  invocation. There is no position tracking, PnL accounting, or risk sizing.
- **Testnet only.** The client is hard-wired to `testnet=True` and to the
  testnet futures URL `https://testnet.binancefuture.com/fapi`. Do not point
  it at real Binance — there are no safeguards beyond that.
- **GTC time-in-force by default** for LIMIT and STOP_LIMIT orders.
- **USDT-M only.** Symbols must end in `USDT`.

## Error Handling

- **Validation errors** (`ValidationError`): bad symbol, side, order type,
  quantity, or price are caught before any network call. The CLI prints
  `❌ Invalid input: ...` and exits with code `1`.
- **API errors** (`APIError`): wraps `BinanceAPIException`,
  `BinanceOrderException`, and `requests.RequestException` (network failures,
  timeouts, DNS errors). The original Binance error message is preserved. The
  CLI prints `❌ Order failed: ...` and exits with code `1`.
- **Unexpected errors:** any other exception is logged with a full traceback
  to `logs/trading_bot.log`, summarized to stdout, and the CLI exits with
  code `1`.

Every order placement — successful or not — is logged at `INFO` (summary) and
`DEBUG` (full payloads), so failures can be reproduced from the log file
alone.
