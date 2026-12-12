import time
import requests
from datetime import datetime, timedelta, timezone
from collections import defaultdict

from telegram_utils import send_telegram
from scoring import calculate_confidence_score
from bot1_config import *

last_alerts = defaultdict(lambda: datetime.min.replace(tzinfo=timezone.utc))
first_seen = {}  # Detecta posibles nuevos listados


def get_bingx_tickers():
    try:
        url = "https://open-api.bingx.com/openApi/swap/v2/quote/ticker"
        r = requests.get(url, timeout=12)
        data = r.json().get("data", [])
        results = []
        for t in data:
            symbol = t.get("symbol", "").replace("-", "")
            if not symbol.endswith("USDT"):
                continue
            change = float(t.get("priceChangePercent", 0) or 0)
            volume = float(t.get("quoteVolume", 0) or 0)
            last = float(t.get("lastPrice", 0) or 0)
            results.append({
                "exchange": "BingX",
                "symbol": symbol,
                "change": change,
                "volume": volume,
                "price": last
            })
        return results
    except Exception as e:
        print(f"[BingX] Error: {e}")
        return []


def get_mexc_tickers():
    try:
        url = "https://api.mexc.com/api/v1/contract/ticker"
        r = requests.get(url, timeout=12)
        data = r.json().get("data", [])
        if isinstance(data, dict):
            data = [data]
        results = []
        for t in data:
            symbol = t.get("symbol", "").replace("_", "")
            if not symbol.endswith("USDT"):
                continue
            change = float(t.get("riseFallRate", 0) or 0) * 100
            volume = float(t.get("amount24", 0) or 0)
            last = float(t.get("lastPrice", 0) or 0)
            results.append({
                "exchange": "MEXC",
                "symbol": symbol,
                "change": change,
                "volume": volume,
                "price": last
            })
        return results
    except Exception as e:
        print(f"[MEXC] Error: {e}")
        return []


def scan():
    all_tickers = []
    if ENABLE_BINGX:
        all_tickers.extend(get_bingx_tickers())
    if ENABLE_MEXC:
        all_tickers.extend(get_mexc_tickers())

    now = datetime.now(timezone.utc)
    scored = []

    for t in all_tickers:
        if t["change"] < MIN_PRICE_CHANGE_PCT or t["volume"] < MIN_VOLUME_USDT:
            continue

        key = f"{t['exchange']}_{t['symbol']}"

        # Detectar posible nuevo listado (primera vez que aparece en el radar)
        is_new = key not in first_seen
        if is_new:
            first_seen[key] = now

        age_hours = (now - first_seen[key]).total_seconds() / 3600

        score = calculate_confidence_score(
            price_change_pct=t["change"],
            volume_usd=t["volume"],
            liquidity_usd=0,
            pair_age_hours=age_hours if is_new else 999,
            relative_volume=1.0
        )

        if is_new and PREFER_NEW_LISTINGS:
            score = min(score + NEW_LISTING_BONUS, 100)

        if score >= MIN_CONFIDENCE_SCORE:
            scored.append({
                **t,
                "score": score,
                "is_new": is_new,
                "age_hours": age_hours
            })

    # Ordenar por score descendente
    scored.sort(key=lambda x: x["score"], reverse=True)

    alerts_sent = 0
    for t in scored:
        if alerts_sent >= MAX_ALERTS_PER_SCAN:
            break

        key = f"{t['exchange']}_{t['symbol']}"
        if now - last_alerts[key] < timedelta(minutes=COOLDOWN_MINUTES):
            continue

        new_tag = "🆕 <b>NUEVO LISTADO</b>" if t["is_new"] else ""
        score_emoji = "🔥" if t["score"] >= 80 else "⚡" if t["score"] >= 70 else "📈"

        msg = (
            f"{score_emoji} <b>PUMP CEX DETECTADO</b> {new_tag}\n\n"
            f"<b>{t['symbol']}</b> → {t['exchange']}\n"
            f"Cambio 24h: <b>+{t['change']:.1f}%</b>\n"
            f"Volumen: <b>${t['volume']:,.0f}</b>\n"
            f"Precio: {t['price']}\n"
            f"Score confianza: <b>{t['score']}/100</b>\n\n"
            f"⏰ {now.strftime('%H:%M:%S')} UTC"
        )

        if send_telegram(msg):
            last_alerts[key] = now
            alerts_sent += 1
            print(f"✅ Alerta CEX: {key} | Score {t['score']} | +{t['change']:.1f}%")


if __name__ == "__main__":
    print("🚀 Bot 1 – CEX Scanner (BingX + MEXC) iniciado")
    print(f"   Min change: {MIN_PRICE_CHANGE_PCT}% | Min volume: ${MIN_VOLUME_USDT:,.0f}")
    print(f"   Min score: {MIN_CONFIDENCE_SCORE} | Interval: {SCAN_INTERVAL_SECONDS}s")
    while True:
        try:
            scan()
        except Exception as e:
            print(f"❌ Error en scan: {e}")
        time.sleep(SCAN_INTERVAL_SECONDS)
