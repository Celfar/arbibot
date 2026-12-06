"""Capa de datos: cotizaciones de dolar/EUR (dolarapi, CriptoYa) y USDT/ARS por exchange (CriptoYa)."""

import json
import urllib.request

CRIPTOYA = "https://criptoya.com/api"
DOLARAPI = "https://dolarapi.com/v1"


def _get_json(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "arbibot/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def fetch_dolar():
    """Cotizaciones oficial/blue/mayorista/tarjeta/MEP/CCL, en ARS."""
    return _get_json(f"{CRIPTOYA}/dolar")


def fetch_usdt_exchanges(volumen_usd):
    """Bid/ask de USDT/ARS por exchange (Binance P2P, Buenbit, Ripio, etc.).

    totalAsk/totalBid ya incluyen la comision de cada plataforma.
    """
    return _get_json(f"{CRIPTOYA}/USDT/ARS/{volumen_usd}")


def fetch_eur_oficial():
    """Cotizacion oficial de EUR/ARS (referencia; no hay blue/MEP/CCL real para EUR)."""
    cotizaciones = _get_json(f"{DOLARAPI}/cotizaciones")
    for c in cotizaciones:
        if c.get("moneda") == "EUR" and c.get("casa") == "oficial":
            return {"compra": c["compra"], "venta": c["venta"]}
    return None
