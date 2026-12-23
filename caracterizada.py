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
