"""
algo_config.py  -  ALL the settings for the gold algo live here.

Read this file top to bottom before you run anything. Every number can be changed.
Times are New York time (the sessions in your strategy notes use New York time).

SAFETY DEFAULTS (please keep them until the backtest and a demo test look good):
  * the bot starts in DRY-RUN mode: it prints what it WOULD do and sends no orders
  * orders are only sent to a DEMO account unless you deliberately unlock live trading
  * every trade has a stop loss, risk is small, and there are daily loss limits
"""

from dataclasses import dataclass


@dataclass
class Config:
    # ---------------- what to trade ----------------
    symbol: str = "XAUUSD"            # Deriv MT5 may call it "XAUUSD" or similar; the bot tries a few names
    symbol_aliases: tuple = ("XAUUSD", "XAUUSD.", "XAUUSDm", "GOLD", "XAUUSD.a")
    timeframe_minutes: int = 15       # candles the strategy reads (M15)

    # ---------------- risk (keep these small) ----------------
    risk_percent: float = 0.5         # % of account equity risked on each trade (0.5 = half a percent)
    max_lots: float = 0.10            # hard cap on trade size, whatever the maths says
    max_trades_per_day: int = 2
    max_consecutive_losses: int = 2   # stop for the day after this many losses in a row
    max_daily_loss_percent: float = 2.0
    max_spread: float = 0.60          # skip entries when the spread is wider than this (gold: dollars)

    # ---------------- strategy rules (version 0, from your notes) ----------------
    # Daily bias: long when the daily close is above its 50 SMA AND the daily 9 EMA is above the 18 EMA;
    # short when both are the other way; otherwise no trade that day.
    # Windows: (name, which session range is the level, entry window start, entry window end) in NEW YORK time.
    #   London window: price must break and retest the ASIAN high/low (bias long -> high, short -> low)
    #   New York window: price must break and retest the LONDON high/low
    windows: tuple = (("London", "asian", "03:00", "08:00"),
                      ("NewYork", "london", "08:00", "12:00"))
    break_buffer_atr: float = 0.05    # a "break" = a candle closes this much (x ATR) beyond the level
    retest_tolerance_atr: float = 0.30
    retest_window_candles: int = 8    # the retest must come within this many candles after the break
    baseline: str = "ema50"           # "ema50" or "sma50": the baseline that must reject the retest
    require_baseline: bool = True
    # stop loss: beyond the retest candle (and the one before it) plus this many ATR
    sl_atr: float = 0.5
    min_risk_atr: float = 0.8         # stop distance is never tighter than this (x ATR)
    max_risk_atr: float = 4.0         # skip the trade if the stop would be wider than this (x ATR)
    # take profit: the next level in your direction (previous day high/low, Asian/London high/low)
    # that gives at least min_rr; if none does, use fallback_rr (set to 0 to skip such trades)
    min_rr: float = 1.5
    fallback_rr: float = 2.0
    breakeven_at_r: float = 0.0       # move the stop to entry after this many R of profit (0 = off)
    close_by_ny: str = "16:00"        # flatten anything still open at this New York time
    day_rollover: str = "NY17"        # "NY17" = trading day starts 17:00 New York

    # ---------------- filters ----------------
    news_blackout_file: str = "news_blackout.csv"   # your own list of high-impact news times (see the example file)
    skip_us_holidays: bool = True
    extra_skip_dates: tuple = ()      # e.g. ("2026-12-24", "2026-12-31")

    # ---------------- backtest assumptions ----------------
    backtest_spread: float = 0.30     # dollars paid per trade in costs
    backtest_start_equity: float = 10000.0

    # ---------------- bot / MT5 ----------------
    magic_number: int = 20261201      # tags this bot's orders so it never touches your other trades
    deviation_points: int = 30        # slippage allowed on market orders
    server_utc_offset_hours: float = None   # broker time minus UTC. None = detect while the market is open
    loop_seconds: int = 5
    stop_file: str = "STOP"           # create a file with this name to stop new trades
    state_file: str = "algo_state.json"
    log_file: str = "algo_log.csv"
