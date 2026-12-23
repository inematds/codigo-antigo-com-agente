# Código Antigo com Agente · Prenda Antes de Mudar

You’ll build a checker that shows which fields changed in each order. It runs on demand in the terminal.

    casos.jsonl → legado.py → congelado.json
    same orders → chosen routine → lote.py compares with the baseline → 0, 1, or 2

Use Bash and Python 3.8+. Tested on Linux with Python 3.12.3 on 23/12/2026. Local service costs are R$ 0. The [optional prompts](PROMPTS.md) (in Portuguese) let you ask the agent to build the checker one step at a time. To reproduce the experience exactly, run all the blocks below in the same terminal session.

## Final Lab Directory Tree

    pedidos/
      legado.py                simulated legacy routine
      casos.jsonl              one sample order per line
      lote.py                  read, freeze, and compare
      congelado.json           input and output recorded from the legacy code
      test_caracterizacao.py   initial behavior test
      direta.py                deliberately simplified control
      caracterizada.py         rewrite that preserves the decisions
      test_kit.py              behavior and terminal tests
      medicao-local.txt              record of your run

## 1. 🧠 Assemble the Batch and Identify the Boundaries

If the pedidos folder already exists, choose a different name in both commands.

```bash
mkdir pedidos
cd pedidos
python3 -V
cat > legado.py <<'ARQUIVO'
"""Simulação de uma rotina de faturamento antiga, em Python."""


def processar(reg):
    ws_b = reg["bruto"]
    ws_d = 0
    ws_f = 800
    ws_s = "OK"
    if reg["tipo"].strip().upper() == "V":
        ws_d = ws_b // 10
        if ws_d > 1500:
            ws_d = 1500
    if ws_b >= 10000:
        ws_f = 0
    if reg["retirada"]:
        ws_f = 0
    if ws_b == 0:
        ws_f = 0
        ws_s = "RECUSADO"
    ws_t = ws_b - ws_d + ws_f
    return dict(status=ws_s, desconto=ws_d, frete=ws_f, total=ws_t)
ARQUIVO
cat > casos.jsonl <<'ARQUIVO'
{"id":"comum","bruto":5000,"tipo":"N","retirada":false}
{"id":"vip","bruto":5000,"tipo":"V","retirada":false}
{"id":"cadastro","bruto":5000,"tipo":" v ","retirada":false}
{"id":"fracao","bruto":5009,"tipo":"V","retirada":false}
{"id":"abaixo","bruto":9999,"tipo":"N","retirada":false}
{"id":"limite","bruto":10000,"tipo":"N","retirada":false}
{"id":"base","bruto":10000,"tipo":"V","retirada":false}
{"id":"teto","bruto":15000,"tipo":"V","retirada":false}
{"id":"excesso","bruto":15010,"tipo":"V","retirada":false}
{"id":"balcao","bruto":5000,"tipo":"N","retirada":true}
{"id":"zero","bruto":0,"tipo":"N","retirada":false}
{"id":"minimo","bruto":1,"tipo":"N","retirada":false}
{"id":"combinado","bruto":10009,"tipo":" v ","retirada":true}
ARQUIVO
wc -l casos.jsonl
python3 -c 'import legado; print(legado.processar(dict(bruto=10000, tipo="V", retirada=False)))'
```

Expect 13 lines and an order with status `OK`, a discount of 1000, a shipping charge of 0, and a total of 9000. The `bruto` field is in cents.

## 2. ⚙️ Capture the Behavior Before Creating the New Versions

```bash
cat > lote.py <<'ARQUIVO'
import argparse
import json
import re
import sys
from importlib import import_module
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
CASOS = RAIZ / "casos.jsonl"
BASE = RAIZ / "congelado.json"
CAMPOS = ("status", "desconto", "frete", "total")


def objeto(pares):
    dados = dict(pares)
    if len(dados) != len(pares):
        raise ValueError("chave JSON repetida")
    return dados


def ler(caminho):
    pedidos = {}
    for n, linha in enumerate(caminho.read_text(encoding="utf8").splitlines(), 1):
        try:
            p = json.loads(linha, object_pairs_hook=objeto)
        except ValueError as erro:
            raise ValueError(f"linha {n}: {erro}") from erro
        if (not isinstance(p, dict) or set(p) != {"id", "tipo", "bruto", "retirada"}
                or not isinstance(p["id"], str) or not re.fullmatch(r"[A-Za-z0-9_-]+", p["id"])
                or type(p["bruto"]) is not int or p["bruto"] < 0
                or type(p["retirada"]) is not bool or not isinstance(p["tipo"], str)):
            raise ValueError(f"pedido inválido na linha {n}")
        if p["id"] in pedidos:
            raise ValueError(f"id repetido: {p['id']}")
        pedidos[p["id"]] = p
    if not pedidos:
        raise ValueError("lote vazio")
    return pedidos


def validar(saida, caso):
    if (not isinstance(saida, dict) or set(saida) != set(CAMPOS)
            or not isinstance(saida["status"], str)
            or any(type(saida[k]) is not int for k in CAMPOS[1:])):
        raise ValueError(f"saída inválida em {caso}")


def executar(pedidos, versao):
    calcular = import_module(versao).processar
    resultados = {}
    for caso, pedido in pedidos.items():
        try:
            saida = calcular(pedido.copy())
            validar(saida, caso)
            resultados[caso] = saida.copy()
        except Exception as erro:
            raise ValueError(f"{versao} em {caso}: {erro}") from erro
    return resultados


def conferir(pedidos, caminho, versao):
    base = json.loads(caminho.read_text(encoding="utf8"), object_pairs_hook=objeto)
    if not isinstance(base, dict) or set(base) != {"pedidos", "resultados"}:
        raise ValueError("estrutura da base inválida")
    # A comparação serializada distingue 1, 1.0 e true.
    if json.dumps(base["pedidos"], sort_keys=True) != json.dumps(pedidos, sort_keys=True):
        raise ValueError("pedidos diferentes dos congelados")
    esperado = base["resultados"]
    if not isinstance(esperado, dict) or esperado.keys() != pedidos.keys():
        raise ValueError("ids incompatíveis na base")
    for caso in pedidos:
        validar(esperado[caso], caso)
    atual = executar(pedidos, versao)
    diferentes = set()
    campos = 0
    for caso in pedidos:
        for campo in CAMPOS:
            antes, depois = esperado[caso][campo], atual[caso][campo]
            if antes != depois:
                diferentes.add(caso)
                campos += 1
                print(f"caso={caso} campo={campo} esperado={antes!r} obtido={depois!r}")
    print(f"{versao} casos={len(pedidos)} divergentes={len(diferentes)} campos={campos}")
    return int(bool(diferentes))


def main():
    parser = argparse.ArgumentParser(description="Compara pedidos com o legado congelado")
    parser.add_argument("acao", choices=["congelar", "legado", "direta", "caracterizada"])
    parser.add_argument("--casos", type=Path, default=CASOS)
    parser.add_argument("--base", type=Path, default=BASE)
    args = parser.parse_args()
    try:
        pedidos = ler(args.casos)
        if args.acao != "congelar":
            return conferir(pedidos, args.base, args.acao)
        dados = dict(pedidos=pedidos, resultados=executar(pedidos, "legado"))
        texto = json.dumps(dados, indent=2, ensure_ascii=False) + "\n"
        with args.base.open("x", encoding="utf8") as arquivo:
            arquivo.write(texto)
        print(f"congelados={len(pedidos)} arquivo={args.base}")
        return 0
    except Exception as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
ARQUIVO
cat > test_caracterizacao.py <<'ARQUIVO'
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
ARQUIVO
python3 lote.py congelar
python3 -m unittest -v test_caracterizacao
python3 lote.py legado
```

Check for `congelados=13`, one passing test with `OK`, and `divergentes=0`. Open `congelado.json` and look for the ID `base`. Stop if you find a difference. The write command refuses to overwrite an existing file.

## 3. 🧠 Build the Control Version and See the Extra Charge

```bash
cat > direta.py <<'ARQUIVO'
"""Controle didático com simplificações deliberadas."""


def processar(pedido):
    bruto = pedido["bruto"]
    desconto = (bruto + 5) // 10 if pedido["tipo"] == "V" else 0
    liquido = bruto - desconto
    frete = 0 if pedido["retirada"] or liquido >= 10000 else 800
    return dict(status="OK", desconto=desconto, frete=frete, total=liquido + frete)
ARQUIVO
codigo=0
python3 lote.py direta || codigo=$?
test "$codigo" -eq 1
```

Look for `caso=base campo=frete esperado=0 obtido=800`. Expect differences in 6 orders and 13 fields. The final check accepts the expected exit code `1`.

## 4. 🧠 Preserve the Decisions in a New Version

```bash
cat > caracterizada.py <<'ARQUIVO'
"""Faturamento em centavos com as decisões separadas por finalidade."""

LIMITE_FRETE_GRATIS = 10000
FRETE_PADRAO = 800
TETO_DESCONTO = 1500


def desconto_vip(bruto, tipo):
    if tipo.strip().upper() != "V":
        return 0
    return min(bruto // 10, TETO_DESCONTO)


def processar(pedido):
    bruto = pedido["bruto"]
    if bruto == 0:
        return dict(status="RECUSADO", desconto=0, frete=0, total=0)

    desconto = desconto_vip(bruto, pedido["tipo"])
    isento = pedido["retirada"] or bruto >= LIMITE_FRETE_GRATIS
    frete = 0 if isento else FRETE_PADRAO
    return dict(status="OK", desconto=desconto, frete=frete, total=bruto - desconto + frete)
ARQUIVO
python3 lote.py caracterizada
```

Expect `casos=13 divergentes=0 campos=0`. Check that shipping uses the gross amount even when a discount applies.

## 5. ⚙️ Verify Behavior, Errors, and Exit Codes

```bash
cat > test_kit.py <<'ARQUIVO'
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
ARQUIVO
python3 -m unittest -v
```

Expect 9 tests and `OK`. The tests use temporary files to check error handling without modifying the baseline.

## 6. ⚙️ Record the Results

```bash
{
  date -Is
  python3 -V
  sha256sum congelado.json
  for versao in legado direta caracterizada
  do
    codigo=0
    python3 lote.py "$versao" || codigo=$?
    echo "saida=$codigo"
  done
} | tee medicao-local.txt
grep '^saida=' medicao-local.txt
```

Expect `0`, `1`, and `0` in that order. Compare the lines with the [kit’s recorded results](medicao.txt). The date comes from your machine. Count the unique IDs and use the table in the [README](README.en.md) to match each decision to the order that isolates it.

## Running the Lab and Troubleshooting

Run each command on demand. Each command exits after processing the batch. Press Ctrl+C to interrupt it. The file `medicao-local.txt` records standard output from the most recent run. Errors appear in the terminal. Exit code `2` calls for investigation.

- If the file already exists when you freeze the baseline, the overwrite protection worked. To repeat the operation, choose a new filename with `--base`.
- The message `pedidos diferentes dos congelados` indicates that the inputs have changed. Restore the original batch or create a new pair of files.
- If you find an unexpected difference, inspect the ID and the first field that changed. Check the discount and shipping charge before changing the total.

## Test Coverage and Adaptation

The batch covers four fields per order. The zero-value pickup test runs separately from the recorded comparison. The suite also exercises invalid inputs, duplicate IDs, missing files, and overwrite protection. Performance, processing order, database effects, concurrency, and equivalence with a COBOL system fall outside its scope. Other values, customer types, and combinations are possible.

To adapt the lab, choose a deterministic routine and isolate external writes. Replace the input schema, output fields, and examples. Hold back new cases for the final evaluation. Record the legacy system’s results before writing the alternative, and discuss each difference with the person responsible for the rule.