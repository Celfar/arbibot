"""Bot monitor de arbitraje USD/ARS/EUR.

NO ejecuta compras, ventas ni transferencias: solo detecta spreads netos de
comisiones entre distintas formas de comprar/vender dolares (oficial, blue,
MEP, CCL, USDT en distintos exchanges) y deja la operacion armada (plataforma
origen/destino, monto, precios) para que la ejecutes vos a mano en cada
punta. Uso: python bot.py
"""

import csv
import os
import time
from datetime import datetime, timezone

import config
import feeds
import spreads
from notifier import alert_telegram, formatear_oportunidad, log


def _init_csv():
    if not os.path.exists(config.OPORTUNIDADES_CSV):
        with open(config.OPORTUNIDADES_CSV, "w", newline="") as f:
            csv.writer(f).writerow([
                "timestamp_utc", "origen", "destino", "precio_compra",
                "precio_venta", "monto_usd", "spread_bruto_pct", "costo_pct",
                "spread_neto_pct", "ganancia_neta_usd", "ganancia_neta_ars",
            ])


def _guardar_csv(op):
    with open(config.OPORTUNIDADES_CSV, "a", newline="") as f:
        csv.writer(f).writerow([
            datetime.now(timezone.utc).isoformat(timespec="seconds"),
            op["origen"], op["destino"], op["precio_compra"], op["precio_venta"],
            op["monto_usd"], op["spread_bruto_pct"], op["costo_pct"],
            op["spread_neto_pct"], op["ganancia_neta_usd"], op["ganancia_neta_ars"],
        ])


def ciclo():
    """Un ciclo: pide cotizaciones, calcula spreads, loguea y alerta.

    Devuelve la lista de oportunidades (puede estar vacia).
    """
    dolar = None
    for _ in range(3):
        try:
            dolar = feeds.fetch_dolar()
            break
        except Exception as e:
            log(f"error pidiendo cotizacion de dolar: {e}")
            time.sleep(2)

    usdt = None
    for _ in range(3):
        try:
            usdt = feeds.fetch_usdt_exchanges(config.VOLUMEN_SIMULADO_USD)
            break
        except Exception as e:
            log(f"error pidiendo USDT/ARS: {e}")
            time.sleep(2)

    eur = None
    try:
        eur = feeds.fetch_eur_oficial()
    except Exception as e:
        log(f"error pidiendo cotizacion de EUR (referencia): {e}")

    if dolar is None and usdt is None:
        log("sin datos de ningun feed, salteo este ciclo")
        return []

    if eur:
        log(f"EUR oficial (referencia): compra {eur['compra']:.2f} / venta {eur['venta']:.2f} ARS")

    oportunidades = spreads.calcular(dolar, usdt, eur, config.VOLUMEN_SIMULADO_USD)

    if not oportunidades:
        log("sin oportunidades con spread neto positivo")
        return []

    log(f"top oportunidades ({len(oportunidades)} con spread neto > 0):")
    for op in oportunidades[:3]:
        log("  " + formatear_oportunidad(op))
        _guardar_csv(op)
        if op["spread_neto_pct"] >= config.UMBRAL_ALERTA_PCT:
            alert_telegram("Oportunidad de arbitraje:\n" + formatear_oportunidad(op))

    return oportunidades


def main():
    log("arbibot iniciado (solo monitorea y notifica -- no ejecuta operaciones)")
    _init_csv()
    while True:
        try:
            ciclo()
        except Exception as e:
            log(f"error inesperado en el ciclo: {e}")
        time.sleep(config.POLL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nbot detenido por el usuario")
