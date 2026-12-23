"""Controle didático com simplificações deliberadas."""


def processar(pedido):
    bruto = pedido["bruto"]
    desconto = (bruto + 5) // 10 if pedido["tipo"] == "V" else 0
    liquido = bruto - desconto
    frete = 0 if pedido["retirada"] or liquido >= 10000 else 800
    return dict(status="OK", desconto=desconto, frete=frete, total=liquido + frete)
