from datetime import datetime, timezone


def calculate_confidence_score(
    price_change_pct: float,
    volume_usd: float,
    liquidity_usd: float = 0,
    pair_age_hours: float = 999,
    relative_volume: float = 1.0
) -> int:
    """
    Calcula un score de confianza de 0 a 100.

    Factores:
    - Cambio de precio     → máximo 30
    - Volumen              → máximo 25
    - Liquidez             → máximo 20
    - Edad del par (nuevo) → máximo 15
    - Volumen relativo     → máximo 10
    """
    score = 0

    # 1. Cambio de precio (máx 30)
    if price_change_pct >= 80:
        score += 30
    elif price_change_pct >= 50:
        score += 25
    elif price_change_pct >= 30:
        score += 20
    elif price_change_pct >= 20:
        score += 15
    elif price_change_pct >= 12:
        score += 10
    elif price_change_pct >= 8:
        score += 5

    # 2. Volumen (máx 25)
    if volume_usd >= 5_000_000:
        score += 25
    elif volume_usd >= 2_000_000:
        score += 20
    elif volume_usd >= 800_000:
        score += 15
    elif volume_usd >= 300_000:
        score += 10
    elif volume_usd >= 100_000:
        score += 6
    elif volume_usd >= 40_000:
        score += 3

    # 3. Liquidez (máx 20) - principalmente útil en DEX
    if liquidity_usd >= 300_000:
        score += 20
    elif liquidity_usd >= 100_000:
        score += 15
    elif liquidity_usd >= 40_000:
        score += 10
    elif liquidity_usd >= 15_000:
        score += 6
    elif liquidity_usd >= 5_000:
        score += 3

    # 4. Edad del par - favorece nuevos listados (máx 15)
    if pair_age_hours <= 3:
        score += 15          # Extremadamente nuevo
    elif pair_age_hours <= 6:
        score += 13
    elif pair_age_hours <= 12:
        score += 11
    elif pair_age_hours <= 24:
        score += 9
    elif pair_age_hours <= 48:
        score += 6
    elif pair_age_hours <= 72:
        score += 3

    # 5. Volumen relativo (máx 10)
    if relative_volume >= 10:
        score += 10
    elif relative_volume >= 6:
        score += 8
    elif relative_volume >= 4:
        score += 6
    elif relative_volume >= 2.5:
        score += 3

    return min(score, 100)


def is_new_listing(pair_age_hours: float, max_hours: float = 48) -> bool:
    """Devuelve True si el par es considerado nuevo."""
    return 0 < pair_age_hours <= max_hours


def hours_since(timestamp_ms: int | float | None) -> float:
    """
    Calcula horas desde un timestamp en milisegundos (DexScreener usa ms).
    Devuelve un número grande si no hay timestamp.
    """
    if not timestamp_ms:
        return 9999.0
    try:
        created = datetime.fromtimestamp(timestamp_ms / 1000, tz=timezone.utc)
        now = datetime.now(timezone.utc)
        return (now - created).total_seconds() / 3600
    except Exception:
        return 9999.0
