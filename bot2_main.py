import time
import requests
from datetime import datetime, timedelta, timezone
from collections import defaultdict

from telegram_utils import send_telegram
from scoring import calculate_confidence_score, hours_since, is_new_listing
from bot2_config import *

last_alerts = defaultdict(lambda: datetime.min.replace(tzinfo=timezone.utc))


def get_boosted_and_trending():
    """
    Combina varias fuentes de DexScreener para detectar early pumps.
    """
    all_pairs = []

    # 1. Token boosts (muy útil para detectar early attention)
    try:
        r = requests.get("https://api.dexscreener.com/token-boosts/top/v1", timeout=12)
        boosts = r.json() or []
        for b in boosts:
            chain = b.get("chainId", "")
            token_address = b.get("tokenAddress", "")
            if chain and token_address:
                try:
                    pr = requests.get(
                        f"https://api.dexscreener.com/latest/dex/tokens/{token_address}",
                        timeout=10
                    )
                    pairs = pr.json().get("pairs", []) or []
                    for p in pairs:
                        p["_source"] = "boost"
                        all_pairs.append(p)
                except Exception:
                    continue
    except Exception as e:
        print(f"Boosts error: {e}")

    # 2. Pares por cadena (volúmenes recientes)
    for chain in CHAINS:
        try:
            r = requests.get(
                f"https://api.dexscreener.com/latest/dex/search?q={chain}",
                timeout=12
            )
            data = r.json()
            pairs = data.get("pairs", []) or []
            for p in pairs:
                p["_source"] = "chain"
                all_pairs.append(p)
        except Exception as e:
            print(f"[{chain}] Error: {e}")

    return all_pairs


def scan():
    pairs = get_boosted_and_trending()
    now = datetime.now(timezone.utc)
    scored = []
    seen_addresses = set()

    for p in pairs:
        try:
            base = p.get("baseToken", {}) or {}
            symbol = base.get("symbol", "???")
            name = base.get("name", "")
            pair_address = p.get("pairAddress", "")
            chain = p.get("chainId", "unknown")

            # Evitar duplicados
            unique_key = f"{chain}_{pair_address}"
            if unique_key in seen_addresses:
                continue
            seen_addresses.add(unique_key)

            # Métricas
            price_change_h1 = float(p.get("priceChange", {}).get("h1", 0) or 0)
            volume_h1 = float(p.get("volume", {}).get("h1", 0) or 0)
            liquidity = float(p.get("liquidity", {}).get("usd", 0) or 0)
            price_usd = float(p.get("priceUsd", 0) or 0)
            pair_created = p.get("pairCreatedAt")
            age_hours = hours_since(pair_created)

            # Filtros básicos
            if price_change_h1 < MIN_PRICE_CHANGE_H1:
                continue
            if volume_h1 < MIN_VOLUME_H1:
                continue
            if liquidity < MIN_LIQUIDITY_USD:
                continue

            # Filtro de nuevos listados
            is_new = is_new_listing(age_hours, MAX_PAIR_AGE_HOURS)
            if REQUIRE_NEW_LISTING and not is_new:
                continue

            # Score
            score = calculate_confidence_score(
                price_change_pct=price_change_h1,
                volume_usd=volume_h1,
                liquidity_usd=liquidity,
                pair_age_hours=age_hours,
                relative_volume=1.0
            )

            if is_new and PREFER_NEW_LISTINGS:
                score = min(score + 8, 100)

            if score >= MIN_CONFIDENCE_SCORE:
                scored.append({
                    "symbol": symbol,
                    "name": name,
                    "chain": chain,
                    "pair_address": pair_address,
                    "change_h1": price_change_h1,
                    "volume_h1": volume_h1,
                    "liquidity": liquidity,
                    "price": price_usd,
                    "age_hours": age_hours,
                    "is_new": is_new,
                    "score": score,
                    "url": p.get("url", f"https://dexscreener.com/{chain}/{pair_address}"),
                    "source": p.get("_source", "unknown")
                })
        except Exception:
            continue

    # Ordenar por score
    scored.sort(key=lambda x: x["score"], reverse=True)

    alerts_sent = 0
    for t in scored:
        if alerts_sent >= MAX_ALERTS_PER_SCAN:
            break

        key = f"{t['chain']}_{t['pair_address']}"
        if now - last_alerts[key] < timedelta(minutes=COOLDOWN_MINUTES):
            continue

        new_tag = "🆕 <b>NUEVO LISTADO</b>" if t["is_new"] else ""
        age_str = f"{t['age_hours']:.1f}h" if t["age_hours"] < 1000 else "N/A"
        score_emoji = "🔥" if t["score"] >= 80 else "⚡" if t["score"] >= 70 else "📈"

        msg = (
            f"{score_emoji} <b>PUMP DEX DETECTADO</b> {new_tag}\n\n"
            f"<b>{t['symbol']}</b> ({t['name'][:30]})\n"
            f"Chain: <b>{t['chain'].upper()}</b>\n"
            f"Cambio 1h: <b>+{t['change_h1']:.1f}%</b>\n"
            f"Volumen 1h: <b>${t['volume_h1']:,.0f}</b>\n"
            f"Liquidez: <b>${t['liquidity']:,.0f}</b>\n"
            f"Precio: ${t['price']}\n"
            f"Edad del par: <b>{age_str}</b>\n"
            f"Score confianza: <b>{t['score']}/100</b>\n\n"
            f"🔗 <a href=\"{t['url']}\">Ver en DexScreener</a>\n"
            f"⏰ {now.strftime('%H:%M:%S')} UTC"
        )

        if send_telegram(msg):
            last_alerts[key] = now
            alerts_sent += 1
            print(f"✅ Alerta DEX: {t['symbol']} ({t['chain']}) | Score {t['score']} | +{t['change_h1']:.1f}% | Age {age_str}")


if __name__ == "__main__":
    print("🚀 Bot 2 – DEX Scanner (DexScreener) iniciado")
    print(f"   Min change 1h: {MIN_PRICE_CHANGE_H1}% | Min vol 1h: ${MIN_VOLUME_H1:,.0f}")
    print(f"   Min liquidity: ${MIN_LIQUIDITY_USD:,.0f} | Min score: {MIN_CONFIDENCE_SCORE}")
    print(f"   Max age: {MAX_PAIR_AGE_HOURS}h | Chains: {CHAINS}")
    while True:
        try:
            scan()
        except Exception as e:
            print(f"❌ Error en scan: {e}")
        time.sleep(SCAN_INTERVAL_SECONDS)
