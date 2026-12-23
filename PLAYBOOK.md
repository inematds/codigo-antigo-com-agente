# Prenda Antes de Mudar · laboratório de pedidos

Você vai construir um conferidor que mostra quais campos mudaram em cada pedido. Ele roda sob demanda no terminal.

    casos.jsonl → legado.py → congelado.json
    mesmos casos → rotina escolhida → lote.py compara com o congelado → 0, 1 ou 2

Use Bash e Python 3.8+. Testado em Linux com Python 3.12.3 em 23/12/2026. Custo local de serviços de R$ 0. Os [prompts opcionais](PROMPTS.md) permitem pedir a construção ao agente por etapa. Para reproduzir exatamente a experiência, execute os blocos abaixo na mesma sessão.

## Árvore final do laboratório

    pedidos/
      legado.py                rotina antiga simulada
      casos.jsonl              um pedido sintético por linha
      lote.py                  leitura, congelamento e comparação
      congelado.json           entradas e saídas gravadas pelo legado
      test_caracterizacao.py   proteção inicial do comportamento
      direta.py                controle com simplificações
      caracterizada.py         reescrita que preserva as decisões
      test_kit.py              testes de comportamento e terminal
      medicao-local.txt              registro da sua execução

## 1. 🧠 Monte o lote e identifique os limites

Se a pasta pedidos já existir, escolha outro nome e use esse nome nos dois comandos.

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

Espere 13 linhas e um pedido OK com desconto 1000, frete 0 e total 9000. O campo bruto está em centavos.

## 2. ⚙️ Registre o comportamento antes de criar as versões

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

Confira congelados=13, um teste OK e divergentes=0. Abra congelado.json e procure o ID base. Pare se houver diferença. O comando de gravação recusa arquivo existente.

## 3. 🧠 Construa o controle e veja a cobrança extra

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

Procure caso=base campo=frete esperado=0 obtido=800. Espere 6 pedidos divergentes e 13 campos. O teste no fim aceita a saída 1 prevista.

## 4. 🧠 Preserve as decisões em uma nova versão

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

Espere casos=13 divergentes=0 campos=0. Confira que o frete usa o bruto mesmo quando há desconto.

## 5. ⚙️ Verifique comportamento, erros e códigos de saída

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

Espere 9 testes e OK. Os testes criam arquivos temporários para verificar erros sem tocar na base.

## 6. ⚙️ Registre os resultados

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

Espere 0, 1 e 0 nessa ordem. Compare as linhas com a [medição do kit](medicao.txt). A data será a da sua máquina. Conte IDs únicos e use a tabela do [README](README.md) para relacionar cada decisão ao pedido que a isola.

## Operação e problemas

Não há agendamento. Cada comando termina depois do lote. Ctrl+C interrompe a execução. O arquivo medicao-local.txt registra a saída normal da última rodada. Erros aparecem no terminal. Código 2 exige investigação.

- Arquivo existente ao congelar indica que a proteção funcionou. Para repetir, escolha um nome novo com `--base`.
- Pedidos diferentes dos congelados indicam que as entradas mudaram. Recupere o lote original ou crie um novo par de arquivos.
- Diferença inesperada pede inspeção do ID e do primeiro campo alterado. Confira desconto e frete antes de mexer no total.

## Fronteira dos testes e adaptação

O lote cobre quatro campos por pedido. O teste de zero com retirada é adicional e fica fora da medição. A suíte também exercita entradas inválidas, IDs repetidos, arquivos ausentes e proteção de gravação. Ela não mede desempenho, ordem de processamento, efeitos em banco, concorrência ou equivalência com um sistema COBOL. Os exemplos não esgotam valores, tipos de cliente ou combinações possíveis.

Para adaptar, escolha uma rotina determinística e isole gravações externas. Troque o esquema de entrada, os campos de saída e os exemplos. Reserve casos inéditos para a avaliação final. Registre os resultados do sistema antigo antes de escrever a alternativa e discuta cada divergência com o responsável pela regra.
