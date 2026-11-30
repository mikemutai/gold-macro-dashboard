"""
datahub.py  -  Free market data for the Gold Desk (no Yahoo Finance)

Where the data comes from:
  * Deriv public feed (free, no account): spot gold and forex candles, daily
    history and live prices. This is the same feed you trade on.
  * A US dollar index built from Deriv forex pairs with the official DXY
    formula (EUR, JPY, GBP, CAD, SEK, CHF), so it is as fresh as the feed.
  * FRED (Federal Reserve Bank of St. Louis, free, no account): US yields,
    real yields, breakeven inflation, credit spreads, the VIX, the S&P 500 and
    the Nasdaq 100 (daily, usually one day behind).
  * CFTC (US government, free): positioning of large funds (see sentiment.py).

Used by gold_macro_check.py, sentiment.py and dashboard.py.
"""

import io
import json
import os
import threading
import time

import pandas as pd
import requests
import websocket  # from the "websocket-client" package

DERIV_URL = "wss://api.derivws.com/trading/v1/options/ws/public"
GOLD = "frxXAUUSD"

# Official DXY weights: pair -> exponent. The index is
#   50.14348112 x EURUSD^-0.576 x USDJPY^0.136 x GBPUSD^-0.119
#               x USDCAD^0.091 x USDSEK^0.042 x USDCHF^0.036
DXY_CONSTANT = 50.14348112
DXY_WEIGHTS = {"frxEURUSD": -0.576, "frxUSDJPY": 0.136, "frxGBPUSD": -0.119,
               "frxUSDCAD": 0.091, "frxUSDSEK": 0.042, "frxUSDCHF": 0.036}


# ----------------------------------------------------------------------------
# DERIV (server side)
# ----------------------------------------------------------------------------

def _frame(candles):
    table = pd.DataFrame(candles)
    table.index = pd.to_datetime(pd.to_numeric(table["epoch"]), unit="s")
    table = table[["open", "high", "low", "close"]].apply(pd.to_numeric)
    return table[~table.index.duplicated(keep="last")].sort_index()


def deriv_candles(codes, granularity=86400, count=400, timeout=12):
    """
    Candles for several Deriv symbols over ONE connection.
    Returns (frames, errors): frames[code] is a table with open/high/low/close
    indexed by time (UTC); errors[code] is a message for symbols that failed.
    """
    frames, errors = {}, {}
    ws = websocket.create_connection(DERIV_URL, timeout=timeout)
    try:
        for code in codes:
            ws.send(json.dumps({"ticks_history": code, "adjust_start_time": 1,
                                "count": count, "end": "latest",
                                "granularity": granularity, "style": "candles"}))
            while True:
                try:
                    reply = json.loads(ws.recv())
                except websocket.WebSocketTimeoutException:
                    errors[code] = "no reply (timeout)"
                    break
                if "error" in reply:
                    errors[code] = str(reply["error"].get("message", reply["error"]))
                    break
                if isinstance(reply.get("candles"), list):
                    if reply["candles"]:
                        frames[code] = _frame(reply["candles"])
                    else:
                        errors[code] = "no candles returned"
                    break
    finally:
        try:
            ws.close()
        except Exception:
            pass
    return frames, errors


def deriv_symbols(timeout=12):
    """Every symbol Deriv's public feed offers (name, code, market)."""
    ws = websocket.create_connection(DERIV_URL, timeout=timeout)
    try:
        ws.send(json.dumps({"active_symbols": "brief"}))
        while True:
            reply = json.loads(ws.recv())
            if "error" in reply:
                raise RuntimeError(str(reply["error"].get("message", reply["error"])))
            if isinstance(reply.get("active_symbols"), list):
                return [{"code": r.get("underlying_symbol") or r.get("symbol"),
                         "name": r.get("underlying_symbol_name") or r.get("display_name"),
                         "market": r.get("market")} for r in reply["active_symbols"]]
    finally:
        try:
            ws.close()
        except Exception:
            pass


def deriv_close(code, granularity=86400, count=400):
    """Closing prices for one Deriv symbol."""
    frames, errors = deriv_candles([code], granularity, count)
    if code not in frames:
        raise RuntimeError(errors.get(code, "no data"))
    return frames[code]["close"]


# If Deriv does not offer a pair, its small weight is held at a typical rate.
# A 10% move in USDSEK changes the index by only about 0.4%.
DXY_REFERENCE = {"frxUSDSEK": 9.5}


def dxy_from_closes(closes):
    """
    US dollar index from forex closes (dict: Deriv code -> close series).
    With all six pairs this is the official DXY formula. If USDSEK is missing,
    it is held at a typical value, which makes the index very slightly approximate.
    Returns a series.
    """
    needed = [c for c in DXY_WEIGHTS if c not in DXY_REFERENCE]
    missing = [c for c in needed if c not in closes]
    if missing:
        raise RuntimeError("missing forex pairs for the dollar index: " + ", ".join(missing))
    used = {c: closes[c] for c in DXY_WEIGHTS if c in closes}
    table = pd.concat(used, axis=1).sort_index().ffill().dropna()
    index = pd.Series(DXY_CONSTANT, index=table.index)
    for code, weight in DXY_WEIGHTS.items():
        if code in table.columns:
            index = index * table[code] ** weight
        else:
            index = index * DXY_REFERENCE[code] ** weight
    return index


def dollar_index(granularity=86400, count=400):
    """Fetch the six pairs and build the dollar index."""
    frames, errors = deriv_candles(list(DXY_WEIGHTS), granularity, count)
    return dxy_from_closes({c: f["close"] for c, f in frames.items()})


# ----------------------------------------------------------------------------
# FRED  (one request for everything, saved copies, no long waits)
# ----------------------------------------------------------------------------
# Why it is built this way: FRED can be slow or rate-limit cloud servers when a
# page asks for many series one by one, each with 60 years of history. So:
#   1. all series are requested together, only the last two years;
#   2. results are kept for 6 hours, and if FRED fails the last good copy is used;
#   3. after a failure we stop asking for a minute instead of waiting again;
#   4. optional: a free FRED API key (fredaccount.stlouisfed.org) makes it reliable.
#      Set it as FRED_API_KEY (Streamlit: Settings > Secrets).

FRED_IDS = ["VIXCLS", "SP500", "NASDAQ100", "DGS10", "DGS2", "T10Y2Y",
            "DFII10", "T10YIE", "BAMLH0A0HYM2"]
FRED_MAX_AGE = 6 * 3600       # seconds a saved series counts as fresh
FRED_RETRY_PAUSE = 60         # seconds to wait after a failure
FRED_HISTORY_DAYS = 760
_FRED_SAVED = {}              # series id -> (time saved, series)
_FRED_STATE = {"blocked_until": 0.0, "last_error": ""}
_FRED_LOCK = threading.Lock()


def _fred_headers():
    return {"User-Agent": "Mozilla/5.0 (Gold Desk dashboard)"}


def _fred_start():
    return (pd.Timestamp.now() - pd.Timedelta(days=FRED_HISTORY_DAYS)).strftime("%Y-%m-%d")


def _fred_csv(ids):
    """One request for several series (the public FRED chart-data endpoint)."""
    last_error = None
    for attempt in range(2):
        try:
            response = requests.get(
                "https://fred.stlouisfed.org/graph/fredgraph.csv",
                params={"id": ",".join(ids), "cosd": _fred_start()},
                headers=_fred_headers(), timeout=(6, 25))
            response.raise_for_status()
            table = pd.read_csv(io.StringIO(response.text))
            dates = pd.to_datetime(table.iloc[:, 0])
            out = {}
            for series_id in ids:
                if series_id in table.columns:
                    values = pd.to_numeric(table[series_id], errors="coerce")
                    values.index = dates
                    values = values.dropna()
                    if len(values):
                        out[series_id] = values
            if out:
                return out
            last_error = RuntimeError("FRED returned no data")
        except Exception as error:
            last_error = error
        time.sleep(1)
    raise last_error


def _fred_api(ids, key):
    """The official FRED API (needs a free key)."""
    out = {}
    for series_id in ids:
        response = requests.get(
            "https://api.stlouisfed.org/fred/series/observations",
            params={"series_id": series_id, "api_key": key, "file_type": "json",
                    "observation_start": _fred_start()},
            headers=_fred_headers(), timeout=(6, 20))
        response.raise_for_status()
        rows = response.json().get("observations", [])
        values = pd.Series(
            pd.to_numeric([r["value"] for r in rows], errors="coerce"),
            index=pd.to_datetime([r["date"] for r in rows])).dropna()
        if len(values):
            out[series_id] = values
    return out


def fred_many(ids):
    """
    Several FRED series at once. Returns (series dict, errors dict).
    Uses saved copies when they are fresh, and the last good copy if FRED fails.
    """
    now = time.time()
    with _FRED_LOCK:
        stale = [i for i in ids if i not in _FRED_SAVED or now - _FRED_SAVED[i][0] > FRED_MAX_AGE]
        if stale and now >= _FRED_STATE["blocked_until"]:
            # fetch the whole standard set together so one request fills the saved copies
            wanted = sorted(set(stale) | (set(FRED_IDS) if set(stale) & set(FRED_IDS) else set()))
            try:
                key = os.environ.get("FRED_API_KEY", "").strip()
                fresh = _fred_api(wanted, key) if key else _fred_csv(wanted)
                for series_id, values in fresh.items():
                    _FRED_SAVED[series_id] = (now, values)
                _FRED_STATE["last_error"] = ""
            except Exception as error:
                _FRED_STATE["blocked_until"] = now + FRED_RETRY_PAUSE
                _FRED_STATE["last_error"] = str(error)
        out, errors = {}, {}
        for series_id in ids:
            if series_id in _FRED_SAVED:
                out[series_id] = _FRED_SAVED[series_id][1]
            else:
                errors[series_id] = _FRED_STATE["last_error"] or "FRED did not respond (will retry shortly)"
    return out, errors


def fred(series_id):
    """One FRED series as a pandas Series (see fred_many for how it is fetched)."""
    series, errors = fred_many([series_id])
    if series_id not in series:
        raise RuntimeError(errors.get(series_id, "no data"))
    return series[series_id]
