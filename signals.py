import os, requests, ccxt, pandas as pd

BINANCE = ccxt.binance()
PAIRS = ["BTC/USDT", "ETH/USDT", "SOL/USDT", "XRP/USDT", "TRX/USDT", "DOGE/USDT"]
TIMEFRAME = "2h"
TOKEN = os.environ["TG_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def ema(s, n): return s.ewm(span=n, adjust=False).mean()

def rsi(close, n=14):
    d = close.diff()
    up = d.clip(lower=0).rolling(n).mean()
    dn = (-d.clip(upper=0)).rolling(n).mean()
    return 100 - 100 / (1 + up / dn)

def atr(df, n=14):
    hl = df.high - df.low
    hc = abs(df.high - df.close.shift())
    lc = abs(df.low - df.close.shift())
    return pd.concat([hl, hc, lc], axis=1).max(axis=1).rolling(n).mean()

def analyze(pair):
    ohlcv = BINANCE.fetch_ohlcv(pair, TIMEFRAME, limit=300)
    df = pd.DataFrame(ohlcv, columns=["t","open","high","low","close","vol"])
    price = df.close.iloc[-1]
    e9 = ema(df.close, 9).iloc[-1]
    e21 = ema(df.close, 21).iloc[-1]
    e50 = ema(df.close, 50).iloc[-1]
    r = rsi(df.close).iloc[-1]
    a = atr(df).iloc[-1]

    if price > e50 and e9 > e21 and r < 65:
        sig = "LONG"
        sl, tp = price - 1.5*a, price + 3*a
    elif price < e50 and e9 < e21 and r > 35:
        sig = "SHORT"
        sl, tp = price + 1.5*a, price - 3*a
    else:
        return f"{pair} | {TIMEFRAME}\nNarx: {price:.5f} | RSI: {r:.1f}\nSIGNAL: NEYTRAL — kutish"

    return (f"{pair} | {TIMEFRAME}\nNarx: {price:.5f} | RSI: {r:.1f}\n"
            f"SIGNAL: {sig}\nKirish: {price:.5f}\nSL: {sl:.5f} | TP: {tp:.5f}")

msg = "\n\n".join(analyze(p) for p in PAIRS)
requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
              json={"chat_id": CHAT_ID, "text": msg})
print("OK")
