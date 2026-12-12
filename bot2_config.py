import os
from dotenv import load_dotenv

load_dotenv()

# Umbrales principales
MIN_PRICE_CHANGE_H1 = float(os.getenv("MIN_PRICE_CHANGE_H1", 15))      # % en 1h
MIN_VOLUME_H1 = float(os.getenv("MIN_VOLUME_H1", 80000))               # Volumen 1h en USD
MIN_LIQUIDITY_USD = float(os.getenv("MIN_LIQUIDITY_USD", 12000))
MIN_CONFIDENCE_SCORE = int(os.getenv("MIN_CONFIDENCE_SCORE", 65))

# Filtro de nuevos listados
MAX_PAIR_AGE_HOURS = float(os.getenv("MAX_PAIR_AGE_HOURS", 48))        # Solo pares < 48h
REQUIRE_NEW_LISTING = os.getenv("REQUIRE_NEW_LISTING", "false").lower() == "true"
PREFER_NEW_LISTINGS = os.getenv("PREFER_NEW_LISTINGS", "true").lower() == "true"

# Timing
SCAN_INTERVAL_SECONDS = int(os.getenv("SCAN_INTERVAL", 45))
COOLDOWN_MINUTES = int(os.getenv("COOLDOWN_MINUTES", 18))

# Cadenas a escanear
CHAINS = os.getenv("CHAINS", "solana,base,bsc,ethereum").split(",")

# Límite de alertas
MAX_ALERTS_PER_SCAN = int(os.getenv("MAX_ALERTS_PER_SCAN", 7))
