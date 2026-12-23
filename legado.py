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
