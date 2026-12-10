import os
import ccxt
import requests

TOKEN = os.environ["TG_TOKEN"]
CHAT = os.environ["CHAT_ID"]

SYMBOLS = ["BTC/USDT", "ETH/USDT", "SOL/USDT", "XRP/USDT", "TRX/USDT", "DOGE/USDT"]

def rsi(closes, period=14):
    if len(closes) < period + 1:
        return 0.0
    gains, losses = [], []
    for i in range(1, len(closes)):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0))
        losses.append(max(-d, 0))
    avg_g = sum(gains[:period]) / period
    avg_l = sum(losses[:period]) / period
    for i in range(period, len(gains)):
        avg_g = (avg_g * (period - 1) + gains[i]) / period
        avg_l = (avg_l * (period - 1) + losses[i]) / period
    if avg_l == 0:
        return 100.0
    return 100 - 100 / (1 + avg_g / avg_l)

def get_ohlcv(symbol):
    for name in ["kraken", "kucoin", "mexc"]:
        try:
            ex = getattr(ccxt, name)({"enableRateLimit": True})
            o = ex.fetch_ohlcv(symbol, "1h", limit=30)
            if len(o) >= 20:
                return o
        except Exception as e:
            print(name, symbol, "ishlamadi:", e)
    return None

lines = []
for s in SYMBOLS:
    o = get_ohlcv(s)
    if o:
        closes = [c[4] for c in o]
        price = closes[-1]
        ma7 = sum(closes[-7:]) / 7
        ma25 = sum(closes[-25:]) / 25
        r = rsi(closes)
        if price > ma7 > ma25:
            sig = "🟢 BUY"
        elif price < ma7 < ma25:
            sig = "🔴 SELL"
        else:
            sig = "⚪️ HOLD"
        lines.append(f"{s} = {price:.6g} | RSI {r:.0f} | MA7 {ma7:.6g} | MA25 {ma25:.6g} | {sig}")
    else:
        lines.append(f"{s}: маълумот олинмади")

text = "📊 Crypto Signals (1h)\n\n" + "\n".join(lines)
try:
    resp = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT, "text": text},
        timeout=30,
    )
    print("Telegram:", resp.status_code)
except Exception as e:
    print("Telegram xato:", e)
print(text)
