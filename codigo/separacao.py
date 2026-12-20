#!/usr/bin/env python3
"""União completa de fonte 269, p. 4, sem as rotinas de localização ou do corte."""
from math import isqrt
from inteiros import (classe, cubo_piso, direcoes, exigir, intervalo, ler,
                      primo_por_divisao, teto)


def verificar():
    dados = ler("separacao.json")
    p, q, n, x = (dados[c] for c in ("p", "q", "N", "X"))
    exigir(primo_por_divisao(p) and primo_por_divisao(q) and p < q <= 4*p, "primos")
    exigir(p*q == n and n >= 320**6 and x == 1+cubo_piso(n-1), "produto ou corte")
    pares = list(direcoes(x))
    exigir(len(pares) == dados["direcoes"], "total de pares")
    lo, hi = isqrt(n)+1, isqrt(4*n)
    exigir(lo <= q <= hi and q+2*p-1-isqrt(8*n-1) == 56, "setor ou altura")
    print("p =", p, "q =", q, "primos por divisão até a raiz. N =", n, "X =", x)
    print("Direções =", len(pares), "domínio =", (lo, hi))

    # Certificação independente do índice do divisor pela expressão (18).
    requeridos = []
    for u, v in pares:
        k = u*v
        passo, resto = classe(k, n)
        verdadeira = v*q+u*p
        exigir(verdadeira % passo == resto, ("classe", u, v))
        j = max(0, verdadeira-(1+isqrt(4*k*n-1))-passo)
        requeridos.append((k*j*j, u, v))
    exigir(min(requeridos) == (5832, 2, 1), "índice do divisor por (18)")

    saida = []
    for indice in (5831, 5832, 6271, 6272):
        faixas = []
        captura = []
        for u, v in pares:
            s = teto(u*v, n, indice)
            par = intervalo(u, v, n, s, conferir=True)
            exigir(par is not None, (indice, u, v))
            a, b = max(lo, par[0]), min(hi, par[1])
            exigir(a <= b, (indice, u, v, "fora do setor"))
            faixas.append((a, b))
            if a <= q <= b:
                captura.append((u, v))
        frente = lo
        lacunas = []
        for a, b in sorted(faixas):
            if a > frente:
                lacunas.append([frente, a-1])
            frente = max(frente, b+1)
        if frente <= hi:
            lacunas.append([frente, hi])
        faltam = sum(b-a+1 for a, b in lacunas)
        saida.append([indice, bool(captura), faltam, len(lacunas)])
        print("J+ =", indice, "q coberto =", bool(captura),
              "livres =", faltam, "lacunas =", lacunas)
        if indice == 5832:
            exigir(captura == [(2, 1)], "entrada por 2/1")
        if indice == 6271:
            exigir(lacunas == dados["lacunas_6271"] and lacunas[1][0] == q+1,
                   "vizinho exterior")
    exigir(saida == dados["estados"], "união diferente de fonte 269")
    exigir(5832 == 2*54**2 and 6272 == 2*56**2, "simplificação de G")
    print("OK. h_div = 54√2, h_* = 56√2, G = 2√2.")


if __name__ == "__main__":
    verificar()
