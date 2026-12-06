"""Salida del bot: log a consola y alerta opcional por Telegram."""

import urllib.parse
import urllib.request
from datetime import datetime, timezone

import config


def now_utc():
    return datetime.now(timezone.utc).strftime("%H:%M:%S")


def log(msg):
    print(f"[{now_utc()}] {msg}", flush=True)


def formatear_oportunidad(op):
    return (
        f"{op['origen']} -> {op['destino']} | "
        f"compra {op['precio_compra']:.2f} / venta {op['precio_venta']:.2f} ARS | "
        f"spread neto {op['spread_neto_pct']:.2f}% | "
        f"monto {op['monto_usd']:.0f} USD -> "
        f"ganancia neta ~{op['ganancia_neta_ars']:.0f} ARS (~{op['ganancia_neta_usd']:.2f} USD)"
    )


def alert_telegram(msg):
    """Manda un mensaje por Telegram si esta configurado. No hace nada si no hay token."""
    if not config.TELEGRAM_TOKEN or not config.TELEGRAM_CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{config.TELEGRAM_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": config.TELEGRAM_CHAT_ID,
        "text": msg,
    }).encode()
    req = urllib.request.Request(url, data=data)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            resp.read()
    except Exception as e:
        log(f"error mandando alerta de Telegram: {e}")
