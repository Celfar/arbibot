"""Pruebas sin red del calculo de spreads (spreads.py). Uso: python -m unittest"""

import unittest

import config
import spreads


def usdt(ask, bid):
    return {"totalAsk": ask, "totalBid": bid}


class CalcularTest(unittest.TestCase):
    def test_sin_datos_no_hay_oportunidades(self):
        self.assertEqual(spreads.calcular(None, None, None, 500.0), [])

    def test_arbitraje_entre_exchanges_descuenta_costo_de_red(self):
        exchanges = {"A": usdt(1000.0, 990.0), "B": usdt(1030.0, 1020.0)}
        ops = spreads.calcular(None, exchanges, None, 500.0)
        self.assertEqual(len(ops), 1)
        op = ops[0]
        self.assertEqual(op["origen"], "USDT en A")
        self.assertEqual(op["destino"], "USDT en B")
        # bruto 2% menos el costo de red expresado en % del monto
        costo_red_pct = config.COSTO_RED_USDT_USD / 500.0 * 100.0
        self.assertAlmostEqual(op["spread_neto_pct"], round(2.0 - costo_red_pct, 3))

    def test_solo_devuelve_spreads_netos_positivos_ordenados(self):
        exchanges = {
            "A": usdt(1000.0, 995.0),
            "B": usdt(1050.0, 1040.0),
            "C": usdt(1010.0, 1005.0),
        }
        ops = spreads.calcular(None, exchanges, None, 500.0)
        self.assertTrue(ops)
        netos = [o["spread_neto_pct"] for o in ops]
        self.assertTrue(all(n > 0 for n in netos))
        self.assertEqual(netos, sorted(netos, reverse=True))

    def test_dolar_oficial_paga_percepcion(self):
        dolar = {"oficial": {"ask": 1000.0}, "blue": {"ask": 1500.0, "bid": 1400.0}}
        ops = spreads.calcular(dolar, {}, None, 500.0)
        oficial_a_blue = [o for o in ops if o["origen"].startswith("dolar oficial")]
        self.assertEqual(len(oficial_a_blue), 1)
        esperado = 40.0 - config.PERCEPCION_GANANCIAS_PCT
        self.assertAlmostEqual(oficial_a_blue[0]["spread_neto_pct"], esperado)


if __name__ == "__main__":
    unittest.main()
