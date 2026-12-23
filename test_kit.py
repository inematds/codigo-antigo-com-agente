import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import caracterizada
from lote import BASE, CASOS, RAIZ, ler


class Comportamento(unittest.TestCase):
    def test_regras_e_controles(self):
        casos = ler(CASOS)
        for caso, valores in {
            "cadastro": (500, 800, 5300),
            "fracao": (500, 800, 5309),
            "base": (1000, 0, 9000),
            "excesso": (1500, 0, 13510),
            "balcao": (0, 0, 5000),
            "abaixo": (0, 800, 10799),
            "limite": (0, 0, 10000),
        }.items():
            with self.subTest(caso=caso):
                d, f, t = valores
                self.assertEqual(caracterizada.processar(casos[caso]),
                                 dict(status="OK", desconto=d, frete=f, total=t))

    def test_zero_com_retirada(self):
        pedido = dict(bruto=0, tipo="V", retirada=True)
        self.assertEqual(caracterizada.processar(pedido),
                         dict(status="RECUSADO", desconto=0, frete=0, total=0))


class Terminal(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = Path(pasta.name)

    def rodar(self, codigo, *args):
        proc = subprocess.run([sys.executable, str(RAIZ / "lote.py"), *args],
                              cwd=self.pasta, capture_output=True, text=True, timeout=5)
        self.assertEqual(proc.returncode, codigo, proc.stdout + proc.stderr)
        if codigo == 2:
            self.assertTrue(proc.stderr)
            self.assertEqual(proc.stdout, "")
        else:
            self.assertEqual(proc.stderr, "")
        return proc.stdout

    def test_paridade(self):
        for nome in ("legado", "caracterizada"):
            self.assertIn("casos=13 divergentes=0 campos=0", self.rodar(0, nome))

    def test_controle(self):
        texto = self.rodar(1, "direta")
        self.assertIn("casos=13 divergentes=6 campos=13", texto)
        self.assertIn("caso=base campo=frete esperado=0 obtido=800", texto)
        ids = {linha.split()[0] for linha in texto.splitlines() if linha.startswith("caso=")}
        self.assertEqual(ids, {"caso=" + i for i in
                               ("cadastro", "fracao", "base", "excesso", "zero", "combinado")})

    def test_congelar_uma_vez(self):
        arquivo = self.pasta / "base.json"
        self.rodar(0, "congelar", "--base", arquivo)
        self.rodar(2, "congelar", "--base", arquivo)
        self.assertEqual(arquivo.read_bytes(), BASE.read_bytes())

    def test_base_invalida(self):
        self.rodar(2, "direta", "--base", "ausente")
        for chave in ("zero", "vip"):
            base = json.loads(BASE.read_text(encoding="utf8"))
            if chave == "zero":
                del base["resultados"][chave]
            else:
                base["resultados"][chave]["frete"] = True
            arquivo = self.pasta / "base.json"
            arquivo.write_text(json.dumps(base), encoding="utf8")
            self.rodar(2, "direta", "--base", arquivo)

    def test_entrada_invalida(self):
        linha = CASOS.read_text(encoding="utf8").splitlines()[0]
        arquivo = self.pasta / "entrada"
        for texto in ("", "{", linha + "\n" + linha, linha.replace("5000", "true"),
                      linha.replace("5000", "-1"), linha.replace("5000", "5001")):
            arquivo.write_text(texto, encoding="utf8")
            self.rodar(2, "legado", "--casos", arquivo)

    def test_acao_invalida(self):
        self.rodar(2, "outra")
