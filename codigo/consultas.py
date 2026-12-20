#!/usr/bin/env python3
"""Teste cruzado da fórmula local da seção 5.4 em entradas já certificadas."""
from math import isqrt
from inteiros import (ajustar, classe, cubo_piso, direcoes, exigir, intervalo,
                      ler, teto)
from local import vizinha


def exigencia(n, x, u, v, sinal):
    a, b = vizinha(u, v, sinal, x)
    k = u*v
    pontas = []
    for d in range(4):
        r, s = a-d*u, b-d*v
        produto = r*s
        # A paridade, sozinha, elimina d >= 2 quando E=3.
        if d >= 2 and produto % 2 == 0:
            continue
        exigir(0 < s <= r <= 4*s and produto <= x and 64*produto**3 > n,
               ("recuo fora da redução", u, v, sinal, d))
        faixa = intervalo(r, s, n, teto(produto, n, 0), conferir=True)
        exigir(faixa is not None, ("oposta sem inteiro", r, s))
        pontas.append(faixa[0] if sinal == 1 else faixa[1])
    z = min(pontas)-1 if sinal == 1 else max(pontas)+1
    if sinal*(v*z*z-u*n) <= 0:
        return 0, len(pontas)
    exigir(sinal*(a*n-b*z*z) > 0 and n < z*z <= 4*n, ("posição", z))
    passo, resto = classe(k, n)
    necessario = ajustar(v*z+(u*n+z-1)//z, passo, resto)
    # O teto inicial s_K é recuperado por raiz inteira, antes do ajuste.
    j = max(0, necessario-passo-(1+isqrt(4*k*n-1)))
    return k*j*j, len(pontas)


def verificar(n, esperado):
    exigir(n >= 320**6 and n % 2 == 1, "hipóteses")
    x = 1+cubo_piso(n-1)
    exigencias = {}
    custo = 0
    for u, v in direcoes(190):
        for sinal in (-1, 1):
            if (sinal == -1 and u == v) or (sinal == 1 and u == 4*v):
                continue
            indice, consultas = exigencia(n, x, u, v, sinal)
            exigencias[u, v, sinal] = indice
            custo += consultas
    maior = max(exigencias.values())
    lados = sorted(lado for lado, valor in exigencias.items() if valor == maior)
    exigir(len(exigencias) == 164 and custo <= 439 and maior == esperado,
           (n, custo, maior, esperado))
    print("N =", n, "consultas =", custo, "J =", maior, "lados =", lados)
    return lados


if __name__ == "__main__":
    g = ler("separacao.json")
    verificar(g["N"], g["estados"][-1][0])
    for item in ler("limiares.json"):
        if item["N"] >= 320**6:
            verificar(item["N"], item["J"])
    # Controle posterior. A prova da ocorrência em 190 não usa esta rotina.
    e = ler("testemunha.json")
    exigir(verificar(e["N"], e["J"]) == [(19, 10, 1)], "lado de 190")
    print("OK. Fórmula local compatível com as uniões completas e com fonte 282.")
