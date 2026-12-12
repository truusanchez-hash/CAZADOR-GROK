# 🚀 Pump Detector Bots (Archivos Planos)

Sistema completo de detección de pumps con **score de confianza** y **filtro de nuevos listados**.

Todos los archivos están en la **raíz** (sin carpetas).

## Archivos

| Archivo | Descripción |
|---------|-------------|
| `bot1_main.py` | Bot CEX (BingX + MEXC) |
| `bot1_config.py` | Configuración Bot 1 |
| `bot2_main.py` | Bot DEX (DexScreener) |
| `bot2_config.py` | Configuración Bot 2 |
| `telegram_utils.py` | Envío de señales a Telegram |
| `scoring.py` | Score de confianza + detección de edad |
| `requirements.txt` | Dependencias |
| `.env.example` | Variables de entorno de ejemplo |
| `Dockerfile` | Para Railway / Docker |
| `railway.toml` | Configuración Railway |

## Configuración rápida

1. Copia el ejemplo de entorno:
   ```bash
   cp .env.example .env
   ```

2. Edita `.env` y pon tus datos:
   ```
   TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
   TELEGRAM_CHAT_ID=123456789
   ```

## Ejecutar localmente

```bash
pip install -r requirements.txt

# Bot 1 - CEX
python bot1_main.py

# Bot 2 - DEX (otra terminal)
python bot2_main.py
```

## Desplegar en Railway

1. Sube todos los archivos a un repo de GitHub (todos en la raíz).
2. Crea **dos servicios** en Railway desde el mismo repo.
3. Servicio 1 → Start Command: `python bot1_main.py`
4. Servicio 2 → Start Command: `python bot2_main.py`
5. Añade las variables de entorno del `.env` en ambos servicios.

## Características

- Score de confianza 0-100
- Prioridad / bonus a nuevos listados
- Cooldown anti-spam
- Límite de alertas por ciclo
- Señales formateadas a Telegram
- Listo para Railway

## Aviso

Herramienta de detección. No es consejo financiero. Opera siempre con gestión de riesgo.
