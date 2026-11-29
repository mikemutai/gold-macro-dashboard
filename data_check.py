"""
data_check.py  -  Checks that every free data source the dashboard uses is working

Run this on your own computer:
  pip install -r requirements.txt
  python data_check.py

It prints OK or FAILED for each source. Copy everything it prints and paste it
back to Claude if anything fails.
"""

import datahub
import sentiment

LINE = "-" * 64


def check(name, function):
    try:
        detail = function()
        print(f"  OK      {name:<34} {detail}")
        return True
    except Exception as error:
        print(f"  FAILED  {name:<34} {str(error)[:70]}")
        return False


def main():
    print("\nGOLD DESK DATA CHECK\n" + LINE)

    print("Deriv (gold, forex, dollar index)")
    frames, errors = datahub.deriv_candles(
        [datahub.GOLD, "frxEURUSD", "frxGBPUSD", "frxUSDJPY", "frxUSDCHF",
         "frxAUDUSD", "frxUSDCAD", "frxUSDSEK"], 86400, 400)
    for code in [datahub.GOLD, "frxEURUSD", "frxGBPUSD", "frxUSDJPY", "frxUSDCHF",
                 "frxAUDUSD", "frxUSDCAD", "frxUSDSEK"]:
        if code in frames:
            last = frames[code]["close"].iloc[-1]
            print(f"  OK      {code:<34} {len(frames[code])} daily candles, last close {last}")
        else:
            print(f"  FAILED  {code:<34} {errors.get(code, 'no data')}")
    check("Dollar index (built from forex)",
          lambda: f"last {datahub.dxy_from_closes({c: f['close'] for c, f in frames.items()}).iloc[-1]:.2f}")

    print("\nFRED (US markets and rates)")
    for series, label in [("VIXCLS", "VIX"), ("SP500", "S&P 500"), ("NASDAQ100", "Nasdaq 100"),
                          ("DGS10", "US 10-year yield"), ("DGS2", "US 2-year yield"),
                          ("DFII10", "10-year real yield"), ("T10YIE", "Breakeven inflation"),
                          ("T10Y2Y", "10y minus 2y"), ("BAMLH0A0HYM2", "High-yield spread")]:
        check(f"{label} ({series})",
              lambda s=series: f"last {datahub.fred(s).iloc[-1]:.2f} on {datahub.fred(s).index[-1]:%d %b %Y}")

    print("\nPositioning, headlines, sentiment")
    check("CFTC gold positioning", lambda: (lambda t, g: f"{g}, latest {t['tonnes'].iloc[-1]:,.0f} t")(*sentiment.cot_gold()))
    check("Google News (Bloomberg query)", lambda: f"{len(sentiment.headlines(sentiment.SOURCES['Bloomberg']))} headlines")
    check("Federal Reserve releases", lambda: f"{len(sentiment.fed_releases())} releases")
    check("CNN Fear & Greed (optional)", lambda: "score %.0f, %s" % sentiment.cnn_fear_greed())
    print(LINE + "\nDone.\n")


if __name__ == "__main__":
    main()
