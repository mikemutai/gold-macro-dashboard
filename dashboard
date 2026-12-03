"""
dashboard.py  -  Auto-updating Gold macro dashboard (built with Streamlit)

It reuses the functions from gold_macro_check.py, so keep both files in the
same folder.

How to run:
  pip install -r requirements.txt
  streamlit run dashboard.py

Your browser opens the dashboard. It refreshes its data every 15 minutes
by itself, as long as the page is open.
"""

import os
from datetime import date, datetime, timezone

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit_oneko import add_oneko
import streamlit.components.v1 as components

import basket
import datahub
import deriv_feed
import gold_macro_check as g
import livechart
import sentiment

try:
    from zoneinfo import ZoneInfo
    LOCAL_TZ = ZoneInfo("Africa/Nairobi")
except Exception:  # if the timezone database is missing, fall back to UTC
    LOCAL_TZ = timezone.utc

st.set_page_config(page_title="Gold Desk", page_icon="🪙", layout="wide")
add_oneko()

STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Exo+2:wght@400;500;600;700&family=Orbitron:wght@500;700;800&family=JetBrains+Mono:wght@400;600&display=swap');
:root { --bg:#020306; --panel:#0A0F1A; --panel2:#0E1524; --line:#1C2738; --edge:#263449;
        --text:#E6F1F5; --muted:#9FB3BD; --cyan:#7CE6FC; --mag:#FC36BE; color-scheme: dark; }

/* ---- fonts (icons are left alone) ---- */
html, body, .stApp, .stApp p, .stApp label, .stApp li, .stApp td, .stApp th, .stApp input,
.stApp textarea, .stApp button, [data-baseweb] { font-family: 'Exo 2', 'Segoe UI', system-ui, sans-serif; }
h1, h2, h3, h4, h5, .hero .hero-title, [data-testid="stMetricValue"], [data-testid="stMetricValue"] div,
button[data-baseweb="tab"] p, [data-testid="stSidebar"] h3 { font-family: 'Orbitron', 'Exo 2', sans-serif !important; }

/* ---- page: deep black with a faint grid and neon glows ---- */
.stApp { color: var(--text) !important; background-attachment: fixed;
  background:
    radial-gradient(900px 520px at 6% -6%, rgba(124,230,252,.11), transparent 62%),
    radial-gradient(800px 520px at 100% 8%, rgba(252,54,190,.10), transparent 58%),
    linear-gradient(rgba(124,230,252,.035) 1px, transparent 1px) 0 0 / 46px 46px,
    linear-gradient(90deg, rgba(124,230,252,.035) 1px, transparent 1px) 0 0 / 46px 46px,
    #020306 !important; }
[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent !important; }
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stHeader"] * { color: var(--muted) !important; }
.block-container { padding-top: 3.6rem !important; max-width: 1450px; }
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: #05080F; }
::-webkit-scrollbar-thumb { background: linear-gradient(#7CE6FC, #FC36BE); border-radius: 8px; }
::selection { background: rgba(252,54,190,.45); color: #fff; }

/* ---- text: everything readable on black ---- */
.stApp p, .stApp li, .stApp label, .stApp td, .stApp th,
.stApp div[data-testid="stMarkdownContainer"] { color: var(--text); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: var(--muted) !important; font-size: .88rem !important; }
h1, h2, h3, h4, h5 { color: var(--cyan) !important; letter-spacing: .02em; }
h3 { font-size: 1.02rem !important; margin-top: .9rem; text-transform: uppercase; letter-spacing: .09em;
     text-shadow: 0 0 16px rgba(124,230,252,.35); }
h3::before { content: ""; display: inline-block; width: 7px; height: 18px; margin-right: 11px; vertical-align: -3px;
     background: linear-gradient(var(--cyan), var(--mag)); border-radius: 2px; box-shadow: 0 0 12px rgba(124,230,252,.7); }
a { color: var(--cyan) !important; }
[data-testid="stWidgetLabel"] p, label p { color: var(--text) !important; font-weight: 600; }

/* ---- inputs ---- */
[data-baseweb="select"] > div, [data-baseweb="input"] > div, [data-baseweb="base-input"],
.stTextInput input, .stNumberInput input { background: rgba(14,21,36,.9) !important; color: var(--text) !important;
    border-color: var(--edge) !important; border-radius: 10px !important; transition: border-color .2s, box-shadow .2s; }
[data-baseweb="select"] > div:hover, [data-baseweb="input"] > div:hover { border-color: var(--cyan) !important; }
[data-baseweb="select"] *, [data-baseweb="input"] input { color: var(--text) !important; }
[data-baseweb="select"] svg { fill: var(--cyan) !important; }
[data-baseweb="popover"] ul, [data-baseweb="menu"] { background: var(--panel2) !important; border: 1px solid var(--edge); }
[data-baseweb="popover"] li, [data-baseweb="popover"] li * { color: var(--text) !important; }
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] { background: #16213A !important; }
[data-baseweb="tag"] { background: #0E2A33 !important; border: 1px solid var(--cyan) !important; box-shadow: 0 0 10px rgba(124,230,252,.25); }
[data-baseweb="tag"] * { color: var(--cyan) !important; }
[data-testid="stSlider"] [role="slider"] { background: var(--cyan) !important; box-shadow: 0 0 12px rgba(124,230,252,.8); }
[data-testid="stSlider"] div, [data-testid="stThumbValue"], [data-testid="stTickBarMin"], [data-testid="stTickBarMax"] { color: var(--text) !important; }
[data-testid="stCheckbox"] span, [data-testid="stRadio"] label p { color: var(--text) !important; }
.stButton > button { background: rgba(14,21,36,.9); color: var(--cyan); border: 1px solid var(--cyan); border-radius: 999px;
    font-weight: 700; letter-spacing: .04em; transition: all .2s; }
.stButton > button:hover { background: var(--cyan); color: #020306; border-color: var(--cyan); box-shadow: 0 0 20px rgba(124,230,252,.55); }

/* ---- tabs ---- */
[data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid rgba(124,230,252,.25); padding-bottom: 0; }
button[data-baseweb="tab"] { background: rgba(10,15,26,.8); border: 1px solid rgba(124,230,252,.16); border-bottom: none;
    border-radius: 6px 16px 0 0; padding: 10px 22px; transition: all .2s; }
button[data-baseweb="tab"] p { color: var(--muted) !important; font-weight: 700; font-size: .76rem; text-transform: uppercase; letter-spacing: .1em; }
button[data-baseweb="tab"]:hover { border-color: var(--cyan); box-shadow: 0 0 16px rgba(124,230,252,.25); }
button[data-baseweb="tab"]:hover p { color: var(--cyan) !important; }
button[data-baseweb="tab"][aria-selected="true"] { background: linear-gradient(135deg, #7CE6FC, #4DBAD6); border-color: var(--cyan);
    box-shadow: 0 0 26px rgba(124,230,252,.5); }
button[data-baseweb="tab"][aria-selected="true"] p { color: #020306 !important; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none; }

/* ---- glass cards ---- */
[data-testid="stMetric"] { background: linear-gradient(150deg, rgba(16,24,40,.88), rgba(7,11,20,.88));
    border: 1px solid rgba(124,230,252,.20); border-left: 3px solid var(--cyan); border-radius: 12px; padding: 14px 18px;
    box-shadow: 0 8px 26px rgba(0,0,0,.55), inset 0 0 24px rgba(124,230,252,.03); backdrop-filter: blur(6px);
    transition: border-color .25s, box-shadow .25s, transform .25s; }
[data-testid="stMetric"]:hover { border-color: rgba(252,54,190,.55); border-left-color: var(--mag);
    box-shadow: 0 8px 30px rgba(0,0,0,.55), 0 0 22px rgba(252,54,190,.22); transform: translateY(-2px); }
[data-testid="stMetricLabel"] p { color: var(--muted) !important; font-weight: 600; font-size: .82rem !important;
    text-transform: uppercase; letter-spacing: .07em; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * { color: #FFFFFF !important; font-size: 1.55rem !important; letter-spacing: .02em; }
[data-testid="stMetricValue"] { text-shadow: 0 0 16px rgba(124,230,252,.45); }
[data-testid="stExpander"] { background: rgba(10,15,26,.85); border: 1px solid rgba(124,230,252,.2); border-radius: 12px; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: var(--text) !important; }
[data-testid="stAlert"] { background: #1A0E17 !important; border: 1px solid var(--mag); border-radius: 10px; box-shadow: 0 0 18px rgba(252,54,190,.2); }
[data-testid="stAlert"] * { color: #FFD6F1 !important; }
[data-testid="stDataFrame"] { border: 1px solid rgba(124,230,252,.2); border-radius: 10px; overflow: hidden; }
[data-testid="stPlotlyChart"] { border: 1px solid rgba(124,230,252,.14); border-radius: 12px; overflow: hidden; background: rgba(5,8,15,.6); }

/* ---- sidebar ---- */
[data-testid="stSidebar"] { background: linear-gradient(180deg, #05080F 0%, #0A0716 100%) !important; border-right: 1px solid rgba(124,230,252,.2); }
[data-testid="stSidebar"] h3 { margin-top: 1.1rem; font-size: .85rem !important; }
[data-testid="stSidebar"] h3::before { height: 14px; }

/* ---- header banner ---- */
@keyframes sweep { 0% { transform: translateX(-120%); } 100% { transform: translateX(220%); } }
@keyframes pulse { 0% { box-shadow: 0 0 0 0 rgba(124,230,252,.65); } 70% { box-shadow: 0 0 0 9px rgba(124,230,252,0); } 100% { box-shadow: 0 0 0 0 rgba(124,230,252,0); } }
@keyframes fadeUp { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
.hero { position: relative; overflow: hidden; display: flex; justify-content: space-between; align-items: center; gap: 16px; margin-bottom: 12px;
    background: linear-gradient(120deg, rgba(2,3,6,.96) 0%, rgba(11,10,26,.96) 55%, rgba(42,10,36,.96) 100%);
    border: 1px solid rgba(124,230,252,.4); border-radius: 18px; padding: 22px 28px;
    box-shadow: 0 0 34px rgba(124,230,252,.14), 0 0 60px rgba(252,54,190,.10), inset 0 0 40px rgba(124,230,252,.04); animation: fadeUp .5s ease both; }
.hero::before { content: ""; position: absolute; top: 0; left: 0; height: 2px; width: 40%;
    background: linear-gradient(90deg, transparent, #7CE6FC, #FC36BE, transparent); animation: sweep 4.5s linear infinite; }
.hero::after { content: ""; position: absolute; inset: 0; pointer-events: none; opacity: .5;
    background: linear-gradient(rgba(124,230,252,.05) 1px, transparent 1px) 0 0 / 100% 4px; }
.hero .hero-over { color: #FC36BE !important; font-size: .72rem; font-weight: 700; letter-spacing: .32em; margin-bottom: 4px; }
.hero .hero-title { font-size: 2rem; font-weight: 800; color: #FFFFFF !important; letter-spacing: .08em; text-shadow: 0 0 24px rgba(124,230,252,.6); }
.hero .hero-title b { color: var(--cyan) !important; }
.hero .hero-sub { color: #B8C7CF !important; font-size: .95rem; margin-top: 4px; }
.hero .hero-right { display: flex; gap: 12px; align-items: center; position: relative; z-index: 2; }
.hero .hero-live { display: inline-flex; align-items: center; gap: 8px; color: var(--cyan) !important; font-weight: 700; letter-spacing: .16em; font-size: .78rem; }
.hero .hero-live i, .ticker .dot-live { width: 9px; height: 9px; border-radius: 50%; background: var(--cyan); display: inline-block; animation: pulse 1.8s infinite; }
.hero .hero-tag { border: 1px solid var(--mag); color: var(--mag) !important; border-radius: 999px; padding: 7px 20px; font-weight: 800;
    letter-spacing: .12em; box-shadow: 0 0 18px rgba(252,54,190,.35), inset 0 0 12px rgba(252,54,190,.15); font-family: 'Orbitron', sans-serif; font-size: .85rem; }

/* ---- price strip ---- */
.ticker { display: flex; flex-wrap: wrap; gap: 8px 26px; align-items: center; padding: 11px 20px; margin: 0 0 16px;
    background: rgba(10,15,26,.72); border: 1px solid rgba(124,230,252,.2); border-radius: 12px; backdrop-filter: blur(6px);
    font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: .92rem; color: #FFFFFF; }
.ticker .t-item { display: inline-flex; align-items: baseline; gap: 8px; }
.ticker .t-item b { color: var(--muted) !important; font-weight: 600; letter-spacing: .1em; font-size: .72rem; }
.ticker .t-up { color: #7CE6FC !important; } .ticker .t-down { color: #FC36BE !important; } .ticker .t-mid { color: #8FA3AD !important; }
.ticker .dot-live.off { background: #4B5A66; animation: none; }

/* ---- pills, cards, headlines ---- */
.pill { display: inline-block; padding: 5px 14px; border-radius: 999px; font-weight: 700; font-size: .85rem; margin: 6px 0; letter-spacing: .04em; }
.pill-up { background: #0E2A33; color: #7CE6FC !important; border: 1px solid rgba(124,230,252,.45); box-shadow: 0 0 14px rgba(124,230,252,.25); }
.pill-down { background: #2A0E22; color: #FC36BE !important; border: 1px solid rgba(252,54,190,.45); box-shadow: 0 0 14px rgba(252,54,190,.25); }
.pill-mid { background: #141C2B; color: #B8C7CF !important; border: 1px solid #2A3646; }
.s-card { position: relative; background: linear-gradient(150deg, rgba(16,24,40,.88), rgba(7,11,20,.88)); border: 1px solid rgba(124,230,252,.16);
    border-radius: 12px; padding: 14px 18px 14px 20px; margin-bottom: 11px; backdrop-filter: blur(6px); animation: fadeUp .45s ease both;
    transition: border-color .25s, box-shadow .25s; }
.s-card::before { content: ""; position: absolute; left: 0; top: 10px; bottom: 10px; width: 3px; border-radius: 3px;
    background: linear-gradient(var(--cyan), var(--mag)); box-shadow: 0 0 10px rgba(124,230,252,.6); }
.s-card:hover { border-color: rgba(124,230,252,.5); box-shadow: 0 0 24px rgba(124,230,252,.14); }
.s-card .s-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; }
.s-card .s-name { color: #FFFFFF !important; font-weight: 700; font-size: 1.02rem; }
.s-card .s-date { color: var(--muted) !important; font-size: .82rem; font-family: 'JetBrains Mono', monospace; }
.s-card .s-body { color: var(--text) !important; margin: 8px 0 6px; line-height: 1.55; font-size: .94rem; }
.s-card .s-watch { color: var(--muted) !important; font-size: .87rem; }
.s-card .s-watch b { color: var(--cyan) !important; }
.s-card a { font-size: .85rem; }
.chip { display: inline-block; padding: 2px 11px; border-radius: 999px; font-weight: 700; font-size: .76rem; margin-left: 8px; letter-spacing: .06em; text-transform: uppercase; }
.chip-Bullish { background: #0E2A33; color: #7CE6FC !important; border: 1px solid rgba(124,230,252,.5); box-shadow: 0 0 10px rgba(124,230,252,.25); }
.chip-Bearish, .chip-Hawkish { background: #2A0E22; color: #FC36BE !important; border: 1px solid rgba(252,54,190,.5); box-shadow: 0 0 10px rgba(252,54,190,.25); }
.chip-Cautious { background: #2A1F08; color: #FFB020 !important; border: 1px solid rgba(255,176,32,.5); }
.chip-Neutral, .chip-Dovish { background: #141C2B; color: #B8C7CF !important; border: 1px solid #2A3646; }
.n-row { display: flex; gap: 12px; align-items: baseline; padding: 9px 6px; border-bottom: 1px solid rgba(124,230,252,.1); transition: background .2s; }
.n-row:hover { background: rgba(124,230,252,.05); }
.n-row .n-mark { font-weight: 800; width: 16px; flex: none; }
.n-row .n-up { color: #7CE6FC !important; text-shadow: 0 0 8px rgba(124,230,252,.6); } .n-row .n-down { color: #FC36BE !important; text-shadow: 0 0 8px rgba(252,54,190,.6); } .n-row .n-mid { color: #6B7C86 !important; }
.n-row .n-title { color: var(--text) !important; }
.n-row .n-meta { color: var(--muted) !important; font-size: .8rem; margin-left: auto; white-space: nowrap; font-family: 'JetBrains Mono', monospace; }

/* ---- phone tiles (mobile page) ---- */
.m-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin: 6px 0 14px; }
.m-tile { background: linear-gradient(150deg, rgba(16,24,40,.9), rgba(7,11,20,.9)); border: 1px solid rgba(124,230,252,.2);
    border-left: 3px solid var(--cyan); border-radius: 12px; padding: 11px 13px; min-width: 0; }
.m-tile.big { grid-column: 1 / -1; border-left-color: var(--mag); }
.m-tile .m-label { color: var(--muted) !important; font-size: .68rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; }
.m-tile .m-value { color: #FFFFFF !important; font-family: 'Orbitron', sans-serif; font-size: 1.28rem; font-weight: 700; margin-top: 3px;
    text-shadow: 0 0 14px rgba(124,230,252,.45); overflow-wrap: anywhere; }
.m-tile.big .m-value { font-size: 1.9rem; }
.m-tile .m-sub { font-size: .8rem; margin-top: 2px; font-family: 'JetBrains Mono', monospace; }
.m-up { color: #7CE6FC !important; } .m-down { color: #FC36BE !important; } .m-mid { color: #9FB3BD !important; }
.m-switch { text-align: center; margin: 4px 0 10px; font-size: .85rem; }

/* ---- small screens (any page) ---- */
@media (max-width: 768px) {
  .block-container { padding: 3rem .75rem 1.2rem !important; }
  .hero { padding: 14px 16px; border-radius: 14px; margin-bottom: 10px; }
  .hero .hero-over { font-size: .58rem; letter-spacing: .2em; }
  .hero .hero-title { font-size: 1.3rem; letter-spacing: .05em; }
  .hero .hero-sub { display: none; }
  .hero .hero-tag { padding: 5px 12px; font-size: .7rem; }
  .hero .hero-live { font-size: .66rem; letter-spacing: .1em; }
  .ticker { gap: 6px 16px; padding: 9px 12px; font-size: .8rem; }
  [data-baseweb="tab-list"] { overflow-x: auto; flex-wrap: nowrap; gap: 5px; }
  button[data-baseweb="tab"] { padding: 8px 12px; white-space: nowrap; flex: none; }
  button[data-baseweb="tab"] p { font-size: .68rem; letter-spacing: .06em; }
  [data-testid="stMetric"] { padding: 11px 13px; }
  [data-testid="stMetricValue"], [data-testid="stMetricValue"] * { font-size: 1.2rem !important; }
  h3 { font-size: .88rem !important; letter-spacing: .06em; }
  .s-card { padding: 12px 14px 12px 16px; } .s-card .s-body { font-size: .9rem; }
  .n-row { flex-wrap: wrap; gap: 4px 10px; } .n-row .n-meta { margin-left: 26px; white-space: normal; }
}
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
</style>
"""
st.markdown(STYLE, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# SIDEBAR: your key levels (edit them here, no need to touch the code)
# ----------------------------------------------------------------------------

def parse_levels(text, fallback):
    """Turn '3500, 3450' into [3450, 3500]. Keep the old levels if typed wrong."""
    try:
        values = sorted(float(x) for x in text.split(",") if x.strip())
        return [int(v) if v == int(v) else v for v in values]
    except ValueError:
        st.sidebar.warning("Levels must be numbers separated by commas.")
        return fallback


with st.sidebar:
    st.markdown("### Layout")
    mobile_layout = st.toggle("Mobile layout", value=(st.query_params.get("view", "") == "mobile"),
                              key="mobile_layout",
                              help="A compact one-column page for phones. On your phone, open the app "
                                   "address with ?view=mobile at the end and bookmark it.")
    st.markdown("### Chart colours")
    chart_theme = st.radio("Theme", ["Neon", "Classic"], horizontal=True,
                           key="chart_theme", label_visibility="collapsed",
                           help="Neon = black, cyan and magenta. Classic = grey, blue and black.")
    st.markdown("### Key levels")
    support_text = st.text_input(
        "Support", ", ".join(str(x) for x in g.SUPPORT_LEVELS))
    resistance_text = st.text_input(
        "Resistance", ", ".join(str(x) for x in g.RESISTANCE_LEVELS))
    st.caption("Update weekly. Separate numbers with commas.")
    with st.expander("About the data and updates"):
        st.markdown(
            "- **Everything updates by itself** while the page is open: the live chart on every "
            "tick, the price strip and macro every few seconds, sentiment every few minutes. "
            "It slows down when the market is closed.\n"
            "- **Live chart, gold, forex:** Deriv feed, live.\n"
            "- **Dollar index:** built from Deriv forex pairs.\n"
            "- **Yields, VIX, S&P 500, Nasdaq, credit:** FRED, daily.\n"
            "- **Fund positioning:** CFTC, weekly.\n"
            "- **Headlines:** Google News, public headlines.\n"
            "- For context, not for trade execution.")

try:   # optional free FRED API key (Streamlit: Settings > Secrets)
    os.environ.setdefault("FRED_API_KEY", st.secrets["FRED_API_KEY"])
except Exception:
    pass

g.SUPPORT_LEVELS = parse_levels(support_text, g.SUPPORT_LEVELS)
g.RESISTANCE_LEVELS = parse_levels(resistance_text, g.RESISTANCE_LEVELS)


# ----------------------------------------------------------------------------
# DATA (cached, so it is only downloaded again after 15 minutes)
# ----------------------------------------------------------------------------

@st.cache_data(ttl=300, show_spinner="Updating data...")
def load_history():
    """
    Daily history: gold, forex and the dollar index from Deriv (one connection),
    real yields from FRED. If one source fails, keep going with the rest.
    """
    data, errors = {"fx": {}}, []
    codes = [datahub.GOLD] + [code for code, _kind in basket.CURRENCIES.values()]
    codes += [c for c in datahub.DXY_WEIGHTS if c not in codes]
    try:
        frames, failed = datahub.deriv_candles(codes, 86400, 400)
    except Exception as error:
        frames, failed = {}, {c: str(error) for c in codes}
    closes = {code: frame["close"] for code, frame in frames.items()}
    if datahub.GOLD in closes:
        data["gold"] = closes[datahub.GOLD]
    else:
        errors.append(f"Could not get gold data: {failed.get(datahub.GOLD, 'no data')}")
    for ccy, (code, _kind) in basket.CURRENCIES.items():
        if code in closes:
            data["fx"][ccy] = closes[code]
        else:
            errors.append(f"Could not get {ccy} rate: {failed.get(code, 'no data')}")
    try:
        data["dollar"] = datahub.dxy_from_closes(closes)
    except Exception as error:
        errors.append(f"Could not build the dollar index: {error}")
    try:
        data["real_yield"] = g.get_real_yield()
    except Exception as error:
        errors.append(f"Could not get real yield data: {error}")
    return data, errors


@st.cache_data(ttl=3)
def load_live():
    """Latest live prices from Deriv (shared by both tabs)."""
    try:
        return deriv_feed.get_live_prices(deriv_feed.SYMBOLS)
    except Exception as error:
        return {}, [str(error)]


def load_data():
    """History (cached) with the live Deriv prices laid over today's bar."""
    history, errors = load_history()
    data = dict(history)
    data["fx"] = dict(history.get("fx", {}))
    live, _live_errors = load_live()
    if "XAU" in live and "gold" in data:
        data["gold"] = deriv_feed.overlay(data["gold"], live["XAU"])
    for code in data["fx"]:
        if code in live:
            data["fx"][code] = deriv_feed.overlay(data["fx"][code], live[code])
    data["live"] = live
    return data, list(errors)


def bias_label(total):
    if total >= 2:
        return "SUPPORTIVE for gold"
    if total <= -2:
        return "AGAINST gold"
    return "MIXED / neutral"


# ----------------------------------------------------------------------------
# THE PAGE (this block re-runs by itself every 15 minutes)
# ----------------------------------------------------------------------------

def show_dashboard():
    data, errors = load_data()
    for message in errors:
        st.warning(message)

    scores, notes = {}, {}
    gold = data.get("gold")
    if gold is not None:
        scores["trend"], notes["trend"] = g.score_trend(gold)
    if "dollar" in data:
        scores["dollar"], notes["dollar"] = g.score_dollar(data["dollar"])
    if "real_yield" in data:
        scores["real_yield"], notes["real_yield"] = g.score_real_yield(
            data["real_yield"])
    total = sum(scores.values())

    # --- Top row: price, bias, last update -----------------------------------
    top1, top2, top3 = st.columns(3)
    if gold is not None:
        price = float(gold.iloc[-1])
        change = price - float(gold.iloc[-2])
        top1.metric("Gold latest price", f"{price:,.1f}", f"{change:+.1f}")
    top2.metric("Macro bias score", f"{total:+d} of {len(scores)}",
                bias_label(total), delta_color="off")
    top3.metric("Last updated",
                datetime.now(LOCAL_TZ).strftime("%H:%M:%S, %d %b"))
    pill = "pill-up" if total >= 2 else "pill-down" if total <= -2 else "pill-mid"
    st.markdown(f'<span class="pill {pill}">Macro bias: {bias_label(total)}</span>',
                unsafe_allow_html=True)
    if "XAU" in data.get("live", {}):
        st.caption("Gold and currency prices: live from Deriv.")
    else:
        st.caption("Deriv live prices are unavailable (the market may be closed). "
                   "Showing the last daily close.")

    # --- The three signals ----------------------------------------------------
    st.subheader("Signals")
    labels = {"trend": "Gold trend", "dollar": "US Dollar",
              "real_yield": "Real yields (10yr)"}
    columns = st.columns(3)
    for column, key in zip(columns, labels):
        if key in scores:
            column.metric(labels[key], f"{scores[key]:+d}")
            column.caption(notes[key])
    st.caption("+1 = supportive for gold, 0 = neutral, -1 = headwind for gold.")

    # --- Gold chart with your trend lines --------------------------------------
    if gold is not None:
        st.subheader("Gold, last 150 days")
        chart = pd.DataFrame({
            "Gold": gold,
            "50 SMA": gold.rolling(50).mean(),
            "9 EMA": gold.ewm(span=9, adjust=False).mean(),
            "18 EMA": gold.ewm(span=18, adjust=False).mean(),
        }).tail(150)
        st.line_chart(chart)

        left, right = st.columns(2)
        with left:
            st.subheader("Key levels")
            for line in g.check_levels(price):
                st.write(line)
        with right:
            st.subheader("Volatility")
            st.write(g.check_volatility(gold))

    # --- Dollar and real yield charts -------------------------------------------
    chart_left, chart_right = st.columns(2)
    if "dollar" in data:
        chart_left.subheader("US Dollar index")
        chart_left.line_chart(data["dollar"].tail(90))
    if "real_yield" in data:
        chart_right.subheader("10yr real yield (%)")
        chart_right.line_chart(data["real_yield"].tail(90))

    # --- Calendar warnings --------------------------------------------------------
    st.subheader("Today's warnings")
    for warning in g.calendar_warnings(date.today()):
        st.write(f"- {warning}")

    # --- Save today's reading to your log ------------------------------------------
    if st.button("Save today's reading to my log") and gold is not None:
        g.save_to_log({
            "date": date.today().isoformat(),
            "gold_close": round(price, 1),
            "trend": scores.get("trend", ""),
            "dollar": scores.get("dollar", ""),
            "real_yield": scores.get("real_yield", ""),
            "total": total,
            "bias": bias_label(total),
        })
        st.success("Saved.")

    if os.path.exists(g.LOG_FILE):
        st.subheader("Your log (last 30 entries)")
        st.dataframe(pd.read_csv(g.LOG_FILE).tail(30))


def show_basket_summary():
    """Daily basket breadth (the chart itself is XAU BASKET on the Live chart tab)."""
    data, _errors = load_data()
    gold, fx = data.get("gold"), data.get("fx", {})
    if gold is None or not fx:
        return
    summary = basket.summarise(basket.build_basket(gold, fx))
    above = int(summary["Above 50 SMA"].sum())
    st.subheader("Gold basket: breadth")
    left, right = st.columns([1, 2])
    left.metric("Gold above its 50 SMA in", f"{above} of {len(summary)} currencies")
    right.write(basket.read_breadth(summary))
    right.caption("See the XAU BASKET chart on the Live chart tab.")
    with st.expander("Table: gold priced in each currency (daily)"):
        st.dataframe(summary.round(2))


def show_macro():
    show_dashboard()
    show_basket_summary()


def embed_html(html, height):
    """Show an HTML page inside the app (newer Streamlit: st.iframe)."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:  # older Streamlit versions
        components.html(html, height=height)


def show_live_chart():
    """Live chart: your browser connects straight to Deriv (no page refresh)."""
    embed_html(livechart.live_chart_html("XAUUSD", "15m", "New York", chart_theme), 930)


@st.cache_data(ttl=240, show_spinner="Reading the markets...")
def load_gauges():
    return sentiment.market_gauges()


@st.cache_data(ttl=3600)
def load_fear_greed():
    return sentiment.cnn_fear_greed()


@st.cache_data(ttl=1800)
def load_cot():
    return sentiment.cot_gold()


@st.cache_data(ttl=240, show_spinner="Reading headlines...")
def load_news(source):
    if source == "Government & central banks":
        return sentiment.headlines(sentiment.GOVERNMENT_QUERY)
    return sentiment.headlines(sentiment.SOURCES[source])


@st.cache_data(ttl=900)
def load_fed():
    return sentiment.fed_releases()


@st.cache_data(ttl=240, show_spinner="Reading headlines...")
def load_all_news():
    """All sources together, for the overall headline mood."""
    everything, failed = [], []
    for name in sentiment.SOURCES:
        try:
            everything += load_news(name)
        except Exception:
            failed.append(name)
    return everything, failed


def stance_chip(stance):
    return f'<span class="chip chip-{stance}">{stance}</span>' if stance else ""


def news_rows(items):
    """Headline list with a coloured mark for the tone of each headline."""
    if not items:
        st.caption("No headlines found.")
        return
    html = []
    for item in items:
        mark, css = ("▲", "n-up") if item["score"] > 0 else ("▼", "n-down") if item["score"] < 0 else ("●", "n-mid")
        when = item["when"].strftime("%d %b %H:%M") if item["when"] else ""
        meta = f'{item["source"]} · {when}'.strip(" ·")
        title = item["title"].replace("<", "&lt;").replace(">", "&gt;")
        html.append(f'<div class="n-row"><span class="n-mark {css}">{mark}</span>'
                    f'<a class="n-title" href="{item["link"]}" target="_blank">{title}</a>'
                    f'<span class="n-meta">{meta}</span></div>')
    st.markdown("".join(html), unsafe_allow_html=True)


def show_sentiment():
    """What the market, Wall Street and top institutions are feeling."""
    top_left, top_right = st.columns([5, 1])
    top_left.caption("Free public data. Bloomberg, S&P Global and WSJ are paywalled, so only "
                     "their public headlines are used. This shows the mood, not trade signals.")
    if top_right.button("Refresh", key="sent_refresh"):
        st.cache_data.clear()
        st.rerun()

    # ---------- overview ----------
    gauges, gauge_errors = load_gauges()
    score, mood, parts = sentiment.risk_mood(gauges)
    news_all, news_failed = load_all_news()
    tone = sentiment.overall_tone(news_all)
    try:
        cot, cot_group = load_cot()
        percentile = float((cot["net"].tail(52) <= cot["net"].iloc[-1]).mean() * 100)
    except Exception:
        cot, cot_group, percentile = None, "", None

    left, right = st.columns([2, 3])
    with left:
        if score is not None:
            st.plotly_chart(sentiment.risk_gauge(score, mood), config={"displayModeBar": False})
            st.caption("Our risk mood (0 = extreme fear, 100 = extreme greed) from the VIX, "
                       "S&P 500 and Nasdaq trend, and the credit spread: "
                       + ", ".join(f"{n} {v}" for n, v in parts) + ".")
        else:
            st.warning("Could not read the market data for the risk mood.")
    with right:
        r1, r2 = st.columns(2)
        by_key = {g_["key"]: g_ for g_ in gauges}
        if "vix" in by_key:
            r1.metric("VIX", f'{by_key["vix"]["value"]:.1f}', f'{by_key["vix"]["chg1"]:+.2f} today',
                      delta_color="inverse")
        try:
            fg, fg_label = load_fear_greed()
            r2.metric("CNN Fear & Greed", f"{fg:.0f}", fg_label, delta_color="off")
        except Exception:
            r2.metric("CNN Fear & Greed", "n/a", "unofficial feed", delta_color="off")
        r3, r4 = st.columns(2)
        if tone:
            lean = "bullish" if tone["bullish"] > tone["bearish"] else "bearish" if tone["bearish"] > tone["bullish"] else "balanced"
            r3.metric("Headline mood (gold)", lean.title(),
                      f'{tone["bullish"]:.0f}% up · {tone["bearish"]:.0f}% down · {tone["count"]} headlines',
                      delta_color="off")
        else:
            r3.metric("Headline mood (gold)", "n/a", delta_color="off")
        if percentile is not None:
            r4.metric("Hedge-fund gold positioning", f"{percentile:.0f}th percentile",
                      f'{cot["tonnes"].iloc[-1]:,.0f} t net long (52-week range)', delta_color="off")
        else:
            r4.metric("Hedge-fund gold positioning", "n/a", delta_color="off")

    # ---------- what Wall Street watches ----------
    st.subheader("What Wall Street is watching")
    if gauge_errors:   # one tidy line per reason instead of one per gauge
        reasons = {}
        for message in gauge_errors:
            name, _, reason = message.partition(": ")
            reasons.setdefault(reason, []).append(name)
        for reason, names in reasons.items():
            st.caption("Could not read " + ", ".join(names) + ". " + reason[:140]
                       + " The page will try again shortly; saved values are used when available.")
    cols = st.columns(4)
    for i, g_ in enumerate(gauges):
        d = g_["decimals"]
        unit_pct = g_["kind"] == "index"
        delta = f'{g_["chg1"]:+.2f}%' if unit_pct else f'{g_["chg1"]:+.{max(d, 2)}f}'
        cols[i % 4].metric(g_["label"], f'{g_["value"]:,.{d}f}', delta,
                           delta_color="inverse" if g_["kind"] in ("vix", "spread") else "normal")
        cols[i % 4].caption(g_["read"])

    # ---------- positioning ----------
    st.subheader("What big funds are doing (CFTC positioning)")
    if cot is not None and len(cot):
        fig = go.Figure(go.Scatter(x=cot["date"], y=cot["tonnes"], mode="lines",
                                   line=dict(color="#7CE6FC", width=2.5), fill="tozeroy",
                                   fillcolor="rgba(124,230,252,0.12)", name="Net long (tonnes)"))
        fig.update_layout(template="plotly_dark", height=300, paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10),
                          yaxis_title="tonnes", font=dict(color="#B8C7CF"),
                          xaxis=dict(gridcolor="#111925"), yaxis=dict(gridcolor="#111925"))
        st.plotly_chart(fig, config={"displayModeBar": False})
        change4 = cot["tonnes"].iloc[-1] - cot["tonnes"].iloc[-5] if len(cot) > 4 else 0
        st.caption(f"{cot_group}, COMEX gold futures, weekly. Latest report "
                   f'{cot["date"].iloc[-1]:%d %b %Y}: {cot["tonnes"].iloc[-1]:,.0f} tonnes net long '
                   f"({change4:+,.0f} t over 4 weeks). Falling positions mean funds are selling; "
                   "very low positions can mean selling is exhausted. Source: CFTC.")
    else:
        st.caption("CFTC positioning is not available right now.")

    # ---------- institutions ----------
    st.subheader("What top institutions are saying")
    views = sentiment.load_views("institution_views.csv")
    if len(views):
        f1, f2 = st.columns(2)
        cats = f1.multiselect("Type", sorted(views["category"].unique()), key="views_cat")
        stances = f2.multiselect("Stance", sorted(views["stance"].unique()), key="views_stance")
        shown_views = views
        if cats:
            shown_views = shown_views[shown_views["category"].isin(cats)]
        if stances:
            shown_views = shown_views[shown_views["stance"].isin(stances)]
        for _, v in shown_views.iterrows():
            date = v["date"].strftime("%d %b %Y") if pd.notna(v["date"]) else ""
            link = f'<a href="{v["url"]}" target="_blank">Source</a>' if v["url"] else ""
            st.markdown(
                f'<div class="s-card"><div class="s-head"><span class="s-name">{v["institution"]}'
                f'{stance_chip(v["stance"])}</span><span class="s-date">{v["category"]} · {v["topic"]} · {date}</span></div>'
                f'<div class="s-body">{v["summary"]}</div>'
                f'<div class="s-watch"><b>Watching:</b> {v["watching"]} &nbsp; {link}</div></div>',
                unsafe_allow_html=True)
        st.caption("Summaries are short paraphrases of public reports and of the World Gold Council "
                   "documents you shared, dated as shown. The stance is about the topic named. "
                   "Edit institution_views.csv in your GitHub repo to add or update entries.")
    else:
        st.caption("Add rows to institution_views.csv to list institution views here.")

    # ---------- headlines ----------
    st.subheader("Headlines by source")
    names = list(sentiment.SOURCES) + ["Government & central banks"]
    source = st.radio("Source", names, horizontal=True, key="news_source", label_visibility="collapsed")
    try:
        items = load_news(source)
        mood_here = sentiment.overall_tone(items)
        if mood_here:
            st.caption(f'{source}: {mood_here["bullish"]:.0f}% of headlines lean bullish for gold, '
                       f'{mood_here["bearish"]:.0f}% bearish, {mood_here["neutral"]:.0f}% neutral.')
        news_rows(items)
    except Exception as error:
        st.caption(f"Could not load {source} headlines: {error}")
    if news_failed:
        st.caption("Not loaded for the overall mood: " + ", ".join(news_failed))
    st.caption("▲ leans bullish for gold, ▼ leans bearish, ● neutral. The mark comes from a simple "
               "word list (for example: rally, safe haven vs. plunge, rate hike), so it is rough.")

    # ---------- government ----------
    st.subheader("Government and central bank releases")
    try:
        fed = load_fed()
        html = []
        for item in fed:
            when = item["when"].strftime("%d %b %Y") if item["when"] else ""
            title = item["title"].replace("<", "&lt;").replace(">", "&gt;")
            html.append(f'<div class="n-row"><span class="n-mark n-mid">●</span>'
                        f'<a class="n-title" href="{item["link"]}" target="_blank">{title}</a>'
                        f'<span class="n-meta">Federal Reserve · {when}</span></div>')
        st.markdown("".join(html) or "No releases found.", unsafe_allow_html=True)
    except Exception as error:
        st.caption(f"Could not load Federal Reserve releases: {error}")


def macro_total(data):
    """Sum of the three macro signals (trend, dollar, real yield) or None."""
    try:
        return (g.score_trend(data["gold"])[0] + g.score_dollar(data["dollar"])[0]
                + g.score_real_yield(data["real_yield"])[0])
    except Exception:
        return None


def tile(label, value, sub="", tone="mid", big=False):
    return (f'<div class="m-tile{" big" if big else ""}"><div class="m-label">{label}</div>'
            f'<div class="m-value">{value}</div><div class="m-sub m-{tone}">{sub}</div></div>')


def pct_change(series):
    if series is None or len(series) < 2:
        return None
    return (float(series.iloc[-1]) / float(series.iloc[-2]) - 1) * 100


def tone_of(change):
    return "mid" if change is None or change == 0 else "up" if change > 0 else "down"


def show_mobile_summary():
    """Compact tiles for the phone page."""
    data, _errors = load_data()
    tiles = []
    gold = data.get("gold")
    if gold is not None and len(gold) > 1:
        ch = pct_change(gold)
        tiles.append(tile("Gold · XAUUSD", f"{float(gold.iloc[-1]):,.2f}",
                          f'{"▲" if ch > 0 else "▼" if ch < 0 else "●"} {abs(ch):.2f}% today', tone_of(ch), big=True))
    total = macro_total(data)
    if total is not None:
        tiles.append(tile("Macro bias", bias_label(total).split(" for")[0].title(), f"score {total:+d} of 3",
                          "up" if total >= 2 else "down" if total <= -2 else "mid"))
    try:
        gauges, _gauge_errors = load_gauges()
        score, mood, _parts = sentiment.risk_mood(gauges)
        by_key = {x["key"]: x for x in gauges}
        if score is not None:
            tiles.append(tile("Risk mood", f"{score:.0f}", mood, "up" if score >= 55 else "down" if score < 45 else "mid"))
        if "vix" in by_key:
            tiles.append(tile("VIX", f'{by_key["vix"]["value"]:.1f}', by_key["vix"]["read"],
                              "down" if by_key["vix"]["value"] >= 20 else "up"))
    except Exception:
        pass
    dollar = data.get("dollar")
    if dollar is not None and len(dollar) > 1:
        ch = pct_change(dollar)
        tiles.append(tile("US dollar index", f"{float(dollar.iloc[-1]):,.2f}", f"{ch:+.2f}%", tone_of(-ch if ch else None)))
    real = data.get("real_yield")
    if real is not None and len(real) > 1:
        ch = float(real.iloc[-1]) - float(real.iloc[-2])
        tiles.append(tile("10y real yield", f"{float(real.iloc[-1]):.2f}%", f"{ch:+.2f} pt", tone_of(-ch if ch else None)))
    try:
        cot, _group = load_cot()
        pctile = float((cot["net"].tail(52) <= cot["net"].iloc[-1]).mean() * 100)
        tiles.append(tile("Fund gold longs", f"{pctile:.0f}th pct", f'{cot["tonnes"].iloc[-1]:,.0f} t net long'))
    except Exception:
        pass
    live = "XAU" in data.get("live", {})
    tiles.append(tile("Feed", "LIVE" if live else "CLOSED", "Deriv" if live else "last close", "up" if live else "mid"))
    st.markdown('<div class="m-grid">' + "".join(tiles) + "</div>", unsafe_allow_html=True)


def show_mobile_chart():
    st.markdown("### Live chart")
    embed_html(livechart.live_chart_html("XAUUSD", "15m", "Nairobi", chart_theme, compact=True), 640)


def show_mobile_bottom():
    st.markdown("### Institutions")
    views = sentiment.load_views("institution_views.csv").head(3)
    for _, v in views.iterrows():
        date_text = v["date"].strftime("%d %b") if pd.notna(v["date"]) else ""
        summary = v["summary"] if len(v["summary"]) < 170 else v["summary"][:167].rsplit(" ", 1)[0] + "..."
        st.markdown(
            f'<div class="s-card"><div class="s-head"><span class="s-name">{v["institution"]}{stance_chip(v["stance"])}</span>'
            f'<span class="s-date">{date_text}</span></div><div class="s-body">{summary}</div></div>',
            unsafe_allow_html=True)
    st.markdown("### Headlines")
    items = []
    for source in ("Bloomberg", "Reuters"):
        try:
            items += load_news(source)[:6]
        except Exception:
            pass
    items.sort(key=lambda x: x["when"].timestamp() if x["when"] else 0, reverse=True)
    news_rows(items[:8])
    st.markdown('<div class="m-switch"><a href="?view=desktop" target="_self">Open the full desktop view</a></div>',
                unsafe_allow_html=True)


def market_is_open(now=None):
    """Gold and forex trade from Sunday evening to Friday evening (UTC)."""
    now = now or datetime.now(timezone.utc)
    weekday = now.weekday()          # Monday = 0
    if weekday == 5:
        return False
    if weekday == 4 and now.hour >= 22:
        return False
    if weekday == 6 and now.hour < 22:
        return False
    return True


# How often each part refreshes itself. Quick while the market is open, slow when closed.
_OPEN = market_is_open()
REFRESH_PRICES = 10 if _OPEN else 120      # price strip
REFRESH_MACRO = 30 if _OPEN else 300       # macro, mobile tiles
REFRESH_SENTIMENT = 300                    # sentiment tab (data has its own cache times)


def show_ticker():
    """Price strip under the banner: gold, dollar, real yield and macro bias."""
    data, _errors = load_data()
    items = []

    def item(label, value, change=None, suffix=""):
        if change is None:
            arrow, css = "", "t-mid"
        else:
            arrow, css = ("▲", "t-up") if change > 0 else ("▼", "t-down") if change < 0 else ("●", "t-mid")
        extra = f'<span class="{css}">{arrow} {abs(change):.2f}{suffix}</span>' if change is not None else ""
        items.append(f'<span class="t-item"><b>{label}</b>{value}{extra}</span>')

    gold = data.get("gold")
    if gold is not None and len(gold) > 1:
        item("XAUUSD", f"{float(gold.iloc[-1]):,.2f}", (float(gold.iloc[-1]) / float(gold.iloc[-2]) - 1) * 100, "%")
    dollar = data.get("dollar")
    if dollar is not None and len(dollar) > 1:
        item("USD INDEX", f"{float(dollar.iloc[-1]):,.2f}", (float(dollar.iloc[-1]) / float(dollar.iloc[-2]) - 1) * 100, "%")
    real = data.get("real_yield")
    if real is not None and len(real) > 1:
        item("10Y REAL", f"{float(real.iloc[-1]):.2f}%", float(real.iloc[-1]) - float(real.iloc[-2]), " pt")
    total = macro_total(data)
    if total is not None:
        css = "t-up" if total >= 2 else "t-down" if total <= -2 else "t-mid"
        items.append(f'<span class="t-item"><b>MACRO BIAS</b><span class="{css}">{bias_label(total)}</span></span>')
    live = "XAU" in data.get("live", {})
    items.append(f'<span class="t-item"><i class="dot-live{"" if live else " off"}"></i>'
                 f'<b>{"LIVE · DERIV" if live else "MARKET CLOSED"}</b></span>')
    items.append(f'<span class="t-item"><b>AUTO-UPDATED</b>{datetime.now(LOCAL_TZ).strftime("%H:%M:%S")}</span>')
    st.markdown('<div class="ticker">' + "".join(items) + "</div>", unsafe_allow_html=True)


st.markdown(
    '<div class="hero"><div><div class="hero-over">GOLD INTELLIGENCE TERMINAL</div>'
    '<div class="hero-title">GOLD <b>DESK</b></div>'
    '<div class="hero-sub">Live charts · XAU basket · market sentiment · price alerts</div></div>'
    '<div class="hero-right"><span class="hero-live"><i></i>LIVE</span>'
    '<span class="hero-tag">XAUUSD</span></div></div>', unsafe_allow_html=True)
auto_prices = st.fragment(run_every=REFRESH_PRICES)
auto_macro = st.fragment(run_every=REFRESH_MACRO)
auto_sentiment = st.fragment(run_every=REFRESH_SENTIMENT)
auto_prices(show_ticker)()
if mobile_layout:
    # One-column phone page. The chart sits outside the refresh timer so it keeps your zoom.
    auto_macro(show_mobile_summary)()
    show_mobile_chart()
    show_mobile_bottom()
else:
    tab_live, tab_sent, tab_macro = st.tabs(
        ["⚡ Live chart", "◈ Market sentiment", "◆ Macro & basket"])
    # The live chart updates itself in the browser, so it sits outside the refresh
    # timers (a refresh would reload it and lose your zoom).
    with tab_live:
        show_live_chart()
    with tab_sent:
        auto_sentiment(show_sentiment)()
    with tab_macro:
        auto_macro(show_macro)()
    st.markdown('<div class="m-switch">On your phone? Open this app with <b>?view=mobile</b> at the end of the '
                'address, or <a href="?view=mobile" target="_self">switch to the mobile layout</a>.</div>',
                unsafe_allow_html=True)

st.caption("Context filter only. Not financial advice and not a trade signal. "
           "Your entry rules decide the trade. This product uses the FRED® API but is not "
           "endorsed or certified by the Federal Reserve Bank of St. Louis.")
