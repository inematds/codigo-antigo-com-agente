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
