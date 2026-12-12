import os
from dotenv import load_dotenv

load_dotenv()

# Umbrales principales
MIN_PRICE_CHANGE_PCT = float(os.getenv("MIN_PRICE_CHANGE_PCT", 18))
MIN_VOLUME_USDT = float(os.getenv("MIN_VOLUME_USDT", 350000))
MIN_CONFIDENCE_SCORE = int(os.getenv("MIN_CONFIDENCE_SCORE", 62))

# Timing
SCAN_INTERVAL_SECONDS = int(os.getenv("SCAN_INTERVAL", 50))
COOLDOWN_MINUTES = int(os.getenv("COOLDOWN_MINUTES", 22))

# Nuevos listados (aproximación en CEX)
PREFER_NEW_LISTINGS = os.getenv("PREFER_NEW_LISTINGS", "true").lower() == "true"
NEW_LISTING_BONUS = int(os.getenv("NEW_LISTING_BONUS", 12))

# Exchanges
ENABLE_BINGX = os.getenv("ENABLE_BINGX", "true").lower() == "true"
ENABLE_MEXC = os.getenv("ENABLE_MEXC", "true").lower() == "true"

# Límite de alertas por ciclo
MAX_ALERTS_PER_SCAN = int(os.getenv("MAX_ALERTS_PER_SCAN", 6))
