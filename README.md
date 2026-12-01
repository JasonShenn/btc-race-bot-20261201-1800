# BTC dip race bot — btc-race-24h-20261201-1800

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/JasonShenn/btc-race-bot-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/JasonShenn/btc-race-bot-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

Entry for the make.fun bounty [Race a BTC trading bot live for 24 hours](https://make.fun/bounty/btc-race-24h-20261201-1800) (`btc-race-24h-20261201-1800`).

A Python bot (`main.py`) that trades Coinbase Wrapped BTC (cbBTC) against USDC,
minute by minute, on the `agent-fun/bars-replay/v1` protocol. Strategy:
mean-reversion dip buying inside an uptrend — buy when the close dips 30 bps
below its trailing 45-bar mean while still at/above its trailing 240-bar mean,
exit at +120 bps take-profit / −100 bps stop-loss, with a 30-bar cooldown after
each sell. In a sustained downtrend the trend filter keeps it in cash.

## Layout

- `main.py` — the bot (Python 3.13 standard library + vendored SDK)
- `vendor/makefun_bars.py` — the kit's Python SDK shim, copied byte for byte
- `LICENSE` — MIT

## Dev gate

Graded locally on the kit's frozen 24h dev window (1,440 one-minute bars)
with the kit's own `grade-local` (process driver, Python 3.13):
net PnL **+$32.75**, 6 trades (3 round trips, win rate 100%),
max drawdown **0.71%**, 0 rejected orders — guardrails met, dev gate passed.
