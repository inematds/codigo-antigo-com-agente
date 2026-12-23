import json
import unittest

from lote import BASE, CASOS, executar, ler


class Caracterizacao(unittest.TestCase):
    def test_legado_congelado(self):
        pedidos = ler(CASOS)
        base = json.loads(BASE.read_text(encoding="utf8"))
        self.assertEqual(base["pedidos"], pedidos)
        atual = executar(pedidos, "legado")
        self.assertEqual(atual.keys(), base["resultados"].keys())
        for caso, saida in atual.items():
            with self.subTest(caso=caso):
                self.assertEqual(saida, base["resultados"][caso])
