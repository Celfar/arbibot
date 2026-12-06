[Leer en español](README.es.md)

# arbibot

A small Python monitor for exchange-rate spreads in Argentina. It compares the different ways to buy and sell US dollars (official, "blue", MEP, CCL and USDT/ARS on several crypto exchanges), subtracts estimated costs and prints the routes where the net spread is positive. The euro official rate is shown as a reference.

**It never trades.** arbibot does not buy, sell or transfer anything and has no access to any account. It only detects and reports: origin, destination, prices, amount and an estimated net gain, so a person can decide and do it by hand. P2P and bank operations need manual steps anyway (transfers, confirmation from the other party), so we kept automation out on purpose.

**This is not financial advice.** The numbers are estimates based on public quotes and example costs. Check them with your own broker or exchange before acting on anything.

## Requirements

- Python 3.9 or newer (tested with 3.14). Standard library only, nothing to install.
- Internet access to two public APIs without keys: [CriptoYa](https://criptoya.com) and [dolarapi.com](https://dolarapi.com).

## Run it

```bash
python bot.py
```

Every 30 seconds it fetches quotes, logs the top three routes and appends them to `oportunidades.csv`. Stop it with Ctrl+C.

Tests (offline, they do not call any API):

```bash
python -m unittest
```

## Configuration

Everything is in `config.py`:

| Setting | What it does |
|---|---|
| `POLL_SECONDS` | Seconds between cycles (default 30). |
| `VOLUMEN_SIMULADO_USD` | Amount in USD used to ask CriptoYa for real order book depth and to estimate the gain. |
| `UMBRAL_ALERTA_PCT` | Minimum net spread (%) to send a Telegram alert. |
| `COMISION_BROKER_PCT`, `IVA_COMISION_PCT`, `PERCEPCION_GANANCIAS_PCT`, `COSTO_RED_USDT_USD` | Costs that no API provides. They are **example values**, they change often and depend on your broker. Review them first if a result looks wrong. |

Optional Telegram alerts are read from environment variables (see `.env.example`):

```bash
export TELEGRAM_TOKEN="token from @BotFather"
export TELEGRAM_CHAT_ID="your chat id"
```

Without them the bot works the same and only logs to the console and the CSV.

## How it is built

| File | Role |
|---|---|
| `bot.py` | Main loop: fetch, compute, log, alert. Retries the dollar and USDT feeds up to three times and skips the cycle if both fail. |
| `feeds.py` | Data layer. Reads CriptoYa (dollar types and USDT/ARS per exchange) and dolarapi.com (EUR). Requests with a timeout. |
| `spreads.py` | Pure functions: builds every buy/sell pair, subtracts costs and returns the positive ones sorted. No network, no side effects. |
| `notifier.py` | Console log and optional Telegram message with `urllib`. |
| `config.py` | All parameters in one place. |
| `test_spreads.py` | Offline tests for the spread math. |

Two kinds of routes are computed:

1. Between USDT exchanges. CriptoYa's `totalAsk` and `totalBid` already include each platform's fee; the bot adds a fixed network cost for moving USDT from one exchange to another.
2. Between dollar types and the best USDT price. The official dollar carries the tax perception; MEP and CCL carry the broker fee plus VAT.

## Known limits

- The official dollar has a monthly purchase cap, so the real volume is small even when the spread is positive.
- MEP and CCL do not settle instantly, not even "CI". There is delay and price risk between both legs, so it is not a simultaneous arbitrage.
- The USDT network cost is a fixed guess. The real one depends on the network you use and on congestion.

## License

MIT. See [LICENSE](LICENSE).

## Contact

Built by Celfar, Resistencia, Argentina. https://celfar.com.ar
