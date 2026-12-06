"""Parametros del bot de arbitraje. Precios en ARS por unidad de USD/EUR, montos en USD."""

import os

# --- Loop ---
POLL_SECONDS = 30  # cada cuanto se recalculan los spreads (cotizaciones, no order book de trading)

# --- Simulacion ---
VOLUMEN_SIMULADO_USD = 500.0  # monto de referencia para pedir profundidad real a CriptoYa y estimar ganancia

# --- Alertas ---
UMBRAL_ALERTA_PCT = 2.0  # spread neto minimo (%) para loguear como oportunidad y avisar por Telegram

# --- Costos (VALORES DE EJEMPLO -- verificar con tu broker/exchange, cambian seguido) ---
COMISION_BROKER_PCT = 0.5        # TODO: comision de la sociedad de bolsa para operar MEP/CCL
IVA_COMISION_PCT = 21.0          # TODO: IVA sobre esa comision
PERCEPCION_GANANCIAS_PCT = 30.0  # TODO: percepcion/retencion vigente al comprar dolar oficial/tarjeta (verificar normativa actual)
COSTO_RED_USDT_USD = 1.0         # TODO: costo estimado de red (ej. TRC20) al retirar USDT entre exchanges distintos

# --- Archivos ---
OPORTUNIDADES_CSV = "oportunidades.csv"

# --- Telegram (opcional; vacio = desactivado) ---
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
