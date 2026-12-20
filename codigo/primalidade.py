#!/usr/bin/env python3
"""Verifica por indução apenas os nós necessários para p e q da nota de origem."""
import json
from math import prod
from pathlib import Path

DADOS = Path(__file__).resolve().parents[1] / "dados"


def verificar():
    entrada = json.loads((DADOS / "testemunha.json").read_text(encoding="utf-8"))
    nos = json.loads((DADOS / "pratt.json").read_text(encoding="utf-8"))
    p, q, n = (entrada[k] for k in ("p", "q", "N"))
    if not (2 < p < q < 2*p and p*q == n and p.bit_length() == q.bit_length() == 93
            and n.bit_length() == 185 and n == entrada["N0"] + 8*entrada["t"]
            and abs(entrada["t"]) <= 2**52 and n % 8 == 3):
        raise ValueError("O produto, tamanho ou deslocamento diverge de fonte 282.")
    provados = {2}
    for no in nos:
        m, g, fatores = no["m"], no["base"], no["fatores"]
        if not (m > 2 and m not in provados and 1 < g < m
                and all(r in provados for r in fatores) and prod(fatores) == m-1):
            raise ValueError(("fatoração incompleta, repetição ou ordem inválida", m))
        if pow(g, m-1, m) != 1:
            raise ValueError(("potência total", m))
        for r in set(fatores):
            if pow(g, (m-1)//r, m) == 1:
                raise ValueError(("ordem própria", m, r))
        provados.add(m)
    if not {p, q} <= provados:
        raise ValueError("A árvore não prova ambos os fatores.")
    print("p =", p, "q =", q)
    print("pq =", n, "bits =", n.bit_length(), "resíduo mod 8 =", n % 8)
    print("t =", entrada["t"], "nós certificados além de 2 =", len(nos))
    print("OK. Ambos os fatores de 93 bits são primos por ordem multiplicativa.")


if __name__ == "__main__":
    verificar()
