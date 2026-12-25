# Linda Raschke 3-10 Oscillator Trading Bot

An experimental cryptocurrency trading bot implementing Linda Raschke's 3-10 Oscillator strategy for automated trading on Binance.

## Strategy Overview

The Linda Raschke 3-10 Oscillator strategy uses:
- **Fast EMA:** 3-period exponential moving average
- **Slow EMA:** 10-period exponential moving average
- **Oscillator:** Difference between fast and slow EMA (Fast EMA - Slow EMA)
- **Signal Line:** 16-period Simple Moving Average (SMA) of the oscillator
- **Trend Filter:** Optional 50 or 200-period EMA to filter trades with overall trend

### Entry Rules
- **LONG:** Oscillator crosses above signal line + price above trend EMA
- **SHORT:** Oscillator crosses below signal line + price below trend EMA

### Exit Rules
- Fixed stop loss: 2% from entry
- Fixed take profit: 4% from entry (2:1 risk-reward ratio)
- Or exit on opposite crossover signal

### Risk Management
- Risk 2% of account balance per trade
- Position size calculated as: (Account Balance × Risk%) / Stop Loss Distance
- Maximum daily loss limit: 5% (configurable)

## Installation

### Prerequisites
- Python 3.11+
- Binance API credentials

### Setup

1. **Clone the repository:**
```bash
git clone https://github.com/VARISVK/simple_algo.git
cd simple_algo
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies** (the TA-Lib wheels include the C library):
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your API keys
```

5. **Configure strategy:**
Edit `config/config.json` to adjust strategy parameters, trading pairs, and risk settings.

## Configuration

### Environment Variables (.env)

See [.env.example](.env.example).

| Variable | Meaning |
|---|---|
| `BINANCE_API_KEY`, `BINANCE_API_SECRET` | Exchange credentials. Use testnet keys from https://testnet.binance.vision/ |
| `BINANCE_TESTNET` | Only `false` trades live; anything else uses the testnet |
| `LOG_LEVEL`, `LOG_FILE` | Logging |
| `ACCOUNT_BALANCE` | Used when the exchange balance cannot be read |
| `MAX_DAILY_LOSS` | Fraction of the day's starting balance |
| `AWS_REGION`, `AWS_SECRETS_MANAGER_SECRET_NAME` | Optional Secrets Manager source |

### Strategy Configuration (config/config.json)
```json
{
  "strategy": {
    "fast_period": 3,
    "slow_period": 10,
    "signal_period": 16,
    "use_trend_filter": true,
    "trend_ema_period": 50
  },
  "trading": {
    "symbol": "BTC/USDT",
    "timeframe": "1h",
    "testnet": true
  },
  "risk": {
    "risk_per_trade": 0.02,
    "stop_loss_pct": 0.02,
    "take_profit_pct": 0.04,
    "max_daily_loss": 0.05,
    "max_position_size": 1000
  }
}
```

`max_position_size` caps a position's value in the quote currency (USDT for BTC/USDT).

## Usage

### Running the Bot

```bash
python main.py
```

Or with custom config:
```bash
python main.py --config path/to/config.json
```

### Backtesting

```bash
# Backtest using Binance public API (no credentials needed)
python backtest.py

# Or with options
python backtest.py --symbol BTC/USDT --timeframe 4h --limit 1000

# Or from CSV file
python backtest.py --csv data/historical_data.csv
```

## Docker Deployment

### Build and Run
```bash
touch trades.db  # otherwise Docker creates a directory with this name
docker-compose up -d
```

### View Logs
```bash
docker-compose logs -f trading-bot
```

## AWS Deployment

See [AWS_DEPLOYMENT.md](AWS_DEPLOYMENT.md) for complete AWS deployment guide.

## Project Structure

```
simple_algo/
├── main.py                 # Entry point
├── backtest.py             # Backtesting engine
├── data_manager.py         # Data fetching and processing
├── config/
│   ├── settings.py         # Configuration management
│   └── config.json         # Strategy parameters
├── strategy/
│   ├── linda_raschke.py    # Strategy implementation
│   └── indicators.py      # Indicator calculations
├── exchange/
│   ├── binance_client.py   # Binance API wrapper
│   └── order_executor.py   # Order execution
├── risk/
│   └── position_manager.py # Risk management
├── utils/
│   ├── logger.py           # Logging configuration
│   └── database.py         # Trade history storage
├── deploy/                 # AWS setup, redeploy and connection check
├── tests/                  # Unit tests
├── requirements.txt
├── Dockerfile
└── README.md
```

## Safety Features

- **Daily Loss Limit:** Stops trading if daily loss exceeds configured limit
- **Position Size Limits:** Maximum position size to prevent over-leveraging
- **Stop Loss/Take Profit:** Automatic exit at predefined levels
- **Error Handling:** Graceful handling of API errors and network issues
- **Rate Limiting:** Built-in rate limiting to avoid API bans
- **Testnet Mode:** Test on Binance testnet before live trading

## Logging

Logs are written to:
- Console (stdout)
- File: `logs/trading_bot.log`

Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

## Database

Trade history is stored in SQLite database (`trades.db`):
- **trades table:** All executed trades
- **signals table:** All generated signals

## Testing

The tests run offline and need no API keys.

```bash
pip install -r requirements-dev.txt
python -m pytest
ruff check . && ruff format --check .
```

## Known Limitations

- A `short` signal sends a spot market sell. Spot cannot short, so this sells any
  coins the account already holds, or fails if it holds none.
- The open position is kept in memory only and is forgotten on restart.
- Stop loss and take profit are checked by polling; no protective order rests on the exchange.
- Live signals use the still-forming candle, while the backtest uses closed candles.

## Important Notes

⚠️ **WARNING:** 
- Always test on Binance testnet before live trading
- Start with small position sizes
- Monitor the bot closely during initial runs
- Never risk more than you can afford to lose
- Cryptocurrency trading involves significant risk

## License

MIT License

## Support

For issues and questions, please open an issue on GitHub.

## Disclaimer

This software is for educational purposes only. Trading cryptocurrencies involves substantial risk of loss. The authors and contributors are not responsible for any financial losses incurred from using this software.
