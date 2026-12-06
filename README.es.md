[Read in English](README.md)

# arbibot

Un monitor chico en Python de las diferencias de cotización del dólar en Argentina. Compara las distintas formas de comprar y vender dólares (oficial, blue, MEP, CCL y USDT/ARS en varios exchanges cripto), descuenta costos estimados y muestra los caminos donde la diferencia neta da positiva. La cotización oficial del euro aparece como referencia.

**Nunca opera.** arbibot no compra, no vende ni transfiere nada, y no tiene acceso a ninguna cuenta. Solo detecta y avisa: origen, destino, precios, monto y una ganancia neta estimada, para que una persona decida y lo haga a mano. Las operaciones P2P y bancarias tienen pasos manuales igual (transferencia, confirmación de la contraparte), así que dejamos la automatización afuera a propósito.

**No es consejo financiero.** Los números son estimaciones hechas con cotizaciones públicas y costos de ejemplo. Revisalos con tu broker o exchange antes de hacer cualquier cosa.

## Requisitos

- Python 3.9 o más nuevo (probado con 3.14). Solo la biblioteca estándar, no hay nada que instalar.
- Acceso a internet a dos APIs públicas sin clave: [CriptoYa](https://criptoya.com) y [dolarapi.com](https://dolarapi.com).

## Cómo se corre

```bash
python bot.py
```

Cada 30 segundos pide las cotizaciones, muestra los tres mejores caminos y los agrega a `oportunidades.csv`. Se corta con Ctrl+C.

Tests (sin internet, no llaman a ninguna API):

```bash
python -m unittest
```

## Configuración

Todo está en `config.py`:

| Parámetro | Qué hace |
|---|---|
| `POLL_SECONDS` | Segundos entre ciclos (30 por defecto). |
| `VOLUMEN_SIMULADO_USD` | Monto en USD con el que se le pide a CriptoYa la profundidad real del libro y se estima la ganancia. |
| `UMBRAL_ALERTA_PCT` | Diferencia neta mínima (%) para mandar un aviso por Telegram. |
| `COMISION_BROKER_PCT`, `IVA_COMISION_PCT`, `PERCEPCION_GANANCIAS_PCT`, `COSTO_RED_USDT_USD` | Costos que no da ninguna API. Son **valores de ejemplo**, cambian seguido y dependen de tu broker. Si un resultado no cierra, revisá esto primero. |

Los avisos por Telegram son opcionales y se leen de variables de entorno (ver `.env.example`):

```bash
export TELEGRAM_TOKEN="token de @BotFather"
export TELEGRAM_CHAT_ID="tu chat id"
```

Sin esas variables el bot anda igual y solo escribe en la consola y en el CSV.

## Cómo está armado

| Archivo | Qué hace |
|---|---|
| `bot.py` | Ciclo principal: pide, calcula, registra y avisa. Reintenta hasta tres veces las cotizaciones del dólar y de USDT, y saltea el ciclo si fallan las dos. |
| `feeds.py` | Capa de datos. Lee CriptoYa (tipos de dólar y USDT/ARS por exchange) y dolarapi.com (euro). Cada pedido tiene tiempo máximo. |
| `spreads.py` | Funciones puras: arma cada par de compra y venta, descuenta costos y devuelve los positivos ordenados. Sin red ni efectos. |
| `notifier.py` | Registro en consola y aviso opcional por Telegram con `urllib`. |
| `config.py` | Todos los parámetros en un solo lugar. |
| `test_spreads.py` | Tests sin red de las cuentas. |

Se calculan dos tipos de caminos:

1. Entre exchanges de USDT. `totalAsk` y `totalBid` de CriptoYa ya incluyen la comisión de cada plataforma; el bot suma un costo fijo de red por mover USDT de un exchange a otro.
2. Entre tipos de dólar y el mejor precio de USDT. El oficial lleva la percepción; MEP y CCL llevan la comisión del broker más IVA.

## Límites conocidos

- El dólar oficial tiene un cupo mensual de compra, así que el volumen real es chico aunque la diferencia dé positiva.
- MEP y CCL no se liquidan en el momento, ni siquiera en "CI". Hay demora y riesgo de precio entre las dos puntas, así que no es un arbitraje simultáneo.
- El costo de red de USDT es una estimación fija. El real depende de la red que uses y de la congestión.

## Licencia

MIT. Ver [LICENSE](LICENSE).

## Contacto

Hecho por Celfar, Resistencia, Argentina. https://celfar.com.ar
