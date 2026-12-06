"""Calculo de spreads netos entre distintas formas de comprar/vender dolares.

Funciones puras: no hacen requests ni ejecutan nada, solo calculan. Cada
oportunidad devuelta trae los datos necesarios para ejecutarla a mano
(plataforma origen/destino, monto, precios de referencia, ganancia neta
estimada).
"""

import config


def _oportunidad(origen, destino, precio_compra, precio_venta, costo_extra_pct,
                  monto_usd, requiere_costo_red=False):
    if precio_compra is None or precio_venta is None or precio_compra <= 0:
        return None
    spread_bruto_pct = (precio_venta - precio_compra) / precio_compra * 100.0
    costo_red_pct = (
        config.COSTO_RED_USDT_USD / monto_usd * 100.0
        if requiere_costo_red and monto_usd else 0.0
    )
    costo_pct = costo_extra_pct + costo_red_pct
    spread_neto_pct = spread_bruto_pct - costo_pct
    ganancia_neta_usd = monto_usd * spread_neto_pct / 100.0
    ganancia_neta_ars = ganancia_neta_usd * precio_compra
    return {
        "origen": origen,
        "destino": destino,
        "precio_compra": round(precio_compra, 2),
        "precio_venta": round(precio_venta, 2),
        "monto_usd": monto_usd,
        "spread_bruto_pct": round(spread_bruto_pct, 3),
        "costo_pct": round(costo_pct, 3),
        "spread_neto_pct": round(spread_neto_pct, 3),
        "ganancia_neta_usd": round(ganancia_neta_usd, 2),
        "ganancia_neta_ars": round(ganancia_neta_ars, 2),
    }


def calcular(dolar, usdt_exchanges, eur, monto_usd=None):
    """Devuelve las oportunidades con spread neto > 0, ordenadas de mayor a menor.

    `eur` no se usa todavia como pata de arbitraje (no hay blue/MEP/CCL real
    para EUR en Argentina); se recibe solo para que el llamador lo loguee
    como referencia.
    """
    monto_usd = monto_usd or config.VOLUMEN_SIMULADO_USD
    oportunidades = []

    validos = {
        nombre: d for nombre, d in (usdt_exchanges or {}).items()
        if d.get("totalAsk") and d.get("totalBid")
    }

    # 1) Arbitraje entre exchanges de USDT/ARS (comision de cada plataforma ya
    #    incluida en totalAsk/totalBid; el costo extra es mover USDT entre exchanges)
    for nombre_compra, d_compra in validos.items():
        for nombre_venta, d_venta in validos.items():
            if nombre_compra == nombre_venta:
                continue
            op = _oportunidad(
                origen=f"USDT en {nombre_compra}",
                destino=f"USDT en {nombre_venta}",
                precio_compra=d_compra["totalAsk"],
                precio_venta=d_venta["totalBid"],
                costo_extra_pct=0.0,
                monto_usd=monto_usd,
                requiere_costo_red=True,
            )
            if op:
                oportunidades.append(op)

    # 2) Entre los distintos "tipos de dolar" (oficial/blue/MEP/CCL) y el mejor USDT
    if dolar:
        comision_mep_ccl_pct = config.COMISION_BROKER_PCT * (1 + config.IVA_COMISION_PCT / 100.0)
        oficial = dolar.get("oficial", {})
        blue = dolar.get("blue", {})
        mep = dolar.get("mep", {}).get("al30", {}).get("ci", {})
        ccl = dolar.get("ccl", {}).get("al30", {}).get("ci", {})

        mejor_compra_nombre = min(validos, key=lambda k: validos[k]["totalAsk"]) if validos else None
        mejor_venta_nombre = max(validos, key=lambda k: validos[k]["totalBid"]) if validos else None
        mejor_compra_usdt = validos[mejor_compra_nombre]["totalAsk"] if mejor_compra_nombre else None
        mejor_venta_usdt = validos[mejor_venta_nombre]["totalBid"] if mejor_venta_nombre else None

        candidatos_compra = {
            "oficial": (oficial.get("ask"), config.PERCEPCION_GANANCIAS_PCT,
                        "dolar oficial (cupo limitado, ver README)"),
            "blue": (blue.get("ask"), 0.0, "dolar blue"),
            "mep": (mep.get("price"), comision_mep_ccl_pct, "dolar MEP (AL30 CI)"),
            "ccl": (ccl.get("price"), comision_mep_ccl_pct, "dolar CCL (AL30 CI)"),
            "cripto": (mejor_compra_usdt, 0.0,
                       f"USDT en {mejor_compra_nombre}" if mejor_compra_nombre else None),
        }
        candidatos_venta = {
            "blue": (blue.get("bid"), 0.0, "dolar blue"),
            "mep": (mep.get("price"), comision_mep_ccl_pct, "dolar MEP (AL30 CI)"),
            "ccl": (ccl.get("price"), comision_mep_ccl_pct, "dolar CCL (AL30 CI)"),
            "cripto": (mejor_venta_usdt, 0.0,
                       f"USDT en {mejor_venta_nombre}" if mejor_venta_nombre else None),
        }

        for clave_c, (precio_c, costo_c, label_c) in candidatos_compra.items():
            for clave_v, (precio_v, costo_v, label_v) in candidatos_venta.items():
                if clave_c == clave_v or label_c is None or label_v is None:
                    continue
                op = _oportunidad(
                    origen=label_c,
                    destino=label_v,
                    precio_compra=precio_c,
                    precio_venta=precio_v,
                    costo_extra_pct=costo_c + costo_v,
                    monto_usd=monto_usd,
                )
                if op:
                    oportunidades.append(op)

    oportunidades = [o for o in oportunidades if o["spread_neto_pct"] > 0]
    oportunidades.sort(key=lambda o: o["spread_neto_pct"], reverse=True)
    return oportunidades
