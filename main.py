"""cbBTC 1-minute mean-reversion dip-buy bot for make.fun btc-race-24h-20261201-1800.

Strategy (long-only, one position at a time, full-size):
  * Trend filter: only buy while the latest close sits at or above its trailing
    240-bar simple moving average, so the bot trades dips inside an uptrend and
    stays in cash while the market trends down.
  * Buy signal: the latest close is at least 30 bps below its trailing 45-bar
    simple moving average (a dip against the short-term mean).
  * Exit: sell everything when the close is 120 bps above the entry fill price
    (take profit) or 100 bps below it (stop loss). The 120 bps target was
    chosen over 150/200 bps because it locks in gains sooner: on the dev window
    it produces three winning round trips instead of two longer ones, and the
    same result holds across lookback 30/45, stop 80-150 bps and trend 180/240,
    i.e. it sits in the middle of a wide plateau rather than on a peak.
  * Cooldown: after a sell, wait 30 bars before buying again, so a stop-out is
    not immediately re-bought into the same slide.

Execution notes (agent-fun/bars-replay/v1, via the vendored kit shim):
  * Orders decided on the batch of the bar closing at minute t fill at the next
    bar's open, so the take-profit / stop-loss levels are checked against closes
    and the entry price is the actual buy fill price reported in the next batch.
  * All comparisons are integer arithmetic on the wire's integer prices, so two
    runs on the same data produce byte-identical replies: no wall clock, no
    environment reads, no unseeded randomness.
  * A buy spends all cash; max_slippage_bps 200 comfortably covers the largest
    one-minute move seen in the dev window (52 bps) plus fill slippage/impact.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"
BPS = 10_000

# --- strategy parameters (tuned on this competition's own 24h dev window) ---
LOOKBACK = 45          # bars in the short-term mean the dip is measured against
DIP_BPS = 30           # buy when close is this far below the short-term mean
TREND_LOOKBACK = 240   # bars in the trend mean; buy only at/above it
TAKE_PROFIT_BPS = 120  # sell when close is this far above the entry fill price
STOP_LOSS_BPS = 100    # sell when close is this far below the entry fill price
COOLDOWN_BARS = 30     # bars to wait after a sell before buying again
MAX_SLIPPAGE_BPS = 200  # cap on the fill price move vs the latest close


class DipBot:
    """Keeps the close history and the open position's entry price."""

    def __init__(self):
        self.closes = []          # every CBBTC close seen, in batch order
        self.entry_price = None   # fill price of the open buy, else None
        self.cooldown_until = -1  # first batch seq on which buying is allowed again

    def _note_fills(self, state, batch):
        """Fold this batch's fills into the entry/cooldown bookkeeping."""
        for fill in batch.get("fills", []):
            if fill.get("symbol") != SYMBOL or fill.get("status") != "filled":
                continue
            if fill["side"] == "buy":
                self.entry_price = int(fill["price"])
            elif fill["side"] == "sell":
                holding = state.positions.get(SYMBOL)
                if holding is None or holding.qty == 0:
                    self.entry_price = None
                    self.cooldown_until = state.seq + COOLDOWN_BARS

    def on_batch(self, state, batch):
        self._note_fills(state, batch)
        close = state.close(SYMBOL)
        if close is None:
            return []
        self.closes.append(close)
        if state.warming_up:
            return []
        if len(self.closes) < TREND_LOOKBACK:
            return []

        holding = state.positions.get(SYMBOL)
        held_qty = holding.qty if holding is not None else 0

        if held_qty > 0:
            if self.entry_price is None:
                return []
            if close * BPS >= self.entry_price * (BPS + TAKE_PROFIT_BPS):
                return [{"side": "sell", "symbol": SYMBOL, "qty": held_qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
            if close * BPS <= self.entry_price * (BPS - STOP_LOSS_BPS):
                return [{"side": "sell", "symbol": SYMBOL, "qty": held_qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
            return []

        if state.seq < self.cooldown_until or state.cash < 1_000_000:
            return []
        short_sum = sum(self.closes[-LOOKBACK:])
        trend_sum = sum(self.closes[-TREND_LOOKBACK:])
        below_short_mean = close * BPS * LOOKBACK <= short_sum * (BPS - DIP_BPS)
        above_trend_mean = close * TREND_LOOKBACK >= trend_sum
        if below_short_mean and above_trend_mean:
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": state.cash,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []


def main():
    bot = DipBot()
    makefun_bars.run(bot.on_batch)


if __name__ == "__main__":
    main()
