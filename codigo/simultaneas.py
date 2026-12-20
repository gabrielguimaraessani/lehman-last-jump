"""Todas as direções que mudam no índice recuperado por auditar_cd.py, para pq."""
import csv
import json
from itertools import product
from math import gcd, isqrt, prod
from pathlib import Path

DADOS = Path(__file__).resolve().parents[1] / "dados"


def exigir(teste, *motivo):
    if not teste:
        raise ArithmeticError(motivo)


def fatorar(n):
    """Divisão até a raiz do cofator. Usada somente no pequeno K e em j."""
    fatores = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            fatores[p] = fatores.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        fatores[n] = 1
    return fatores


def intervalo(u, v, n, s):
    largura = isqrt(s * s - 4 * u * v * n)
    return (s - largura + 2 * v - 1) // (2 * v), (s + largura) // (2 * v)


def orientar(k, primos):
    # Uma potência prima inteira vai para u ou para v. Cada distribuição é única.
    potencias = []
    resto = k
    for p in primos:
        potencia = 1
        while resto % p == 0:
            potencia *= p
            resto //= p
        if potencia > 1:
            potencias.append(potencia)
    exigir(resto == 1, "fatoração incompleta", k)
    for escolhas in product(*[(1, potencia) for potencia in potencias]):
        v = prod(escolhas)
        u = k // v
        if v <= u <= 4 * v:
            exigir(gcd(u, v) == 1, "primitividade", u, v)
            yield u, v


def conferir():
    dados = json.loads((DADOS / "testemunha.json").read_text(encoding="utf-8"))
    n = dados["p"] * dados["q"]
    with (DADOS / "lados_pq.csv").open(encoding="ascii", newline="") as tabela:
        lado = max(csv.DictReader(tabela), key=lambda linha: int(linha["J_lado"]))
    u, v, j, indice, fim = (int(lado[c]) for c in ("u", "v", "j", "J_lado", "z"))
    k = u * v
    exigir(indice == k * j**2 and j > 0 and lado["sinal"] == "1", "índice ou lado")
    fk, fj = fatorar(k), fatorar(j)
    exigir(all(e == 1 for e in fk.values()) and k % 2 == 0, "núcleo par livre", fk)
    exigir(indice**3 < n, "algum produto candidato pode exceder X")
    # Todos os K' são pares. A classe é sempre a ímpar e o passo é dois.
    s_antigo = 1 + isqrt(4 * k * n - 1) + j
    exigir(s_antigo % 2 == 1 and s_antigo + 2 == int(lado["s"]), "classe da âncora")
    inicio = intervalo(u, v, n, s_antigo)[1] + 1
    exigir(inicio <= fim, "lacuna vazia")
    print(f"J={indice}, K={k}, fatores de K={fk}, fatores de j={fj}.")
    print(f"Lacuna de C e D: [{inicio},{fim}].")
    divs = sorted(prod(itens) for itens in product(*[[p**i for i in range(e + 1)]
                                                     for p, e in fj.items()]))
    novos = []
    total = efetivos = 0
    print("d | produto | j' | classe permite salto | pares primitivos no setor")
    for d in divs:
        outro_k, outro_j = k * d**2, j // d
        exigir(outro_k * outro_j**2 == indice, "decomposição")
        anterior = 1 + isqrt(4 * outro_k * n - 1) + outro_j
        muda = anterior % 2 == 1
        pares = sorted(orientar(outro_k, sorted(fk.keys() | fj.keys())))
        print(f"{d} | {outro_k} | {outro_j} | {muda} | {pares}")
        total += len(pares)
        for a, b in pares:
            # O primeiro ímpar a partir de anterior só sobe se anterior já era ímpar.
            l, r = intervalo(a, b, n, anterior + int(not muda))
            exigir(r < inicio or l > fim, "cobertura prematura", a, b)
            if muda:
                efetivos += 1
                l, r = intervalo(a, b, n, anterior + 2)
                if l <= fim and r >= inicio:
                    novos.append((a, b))
                    exigir(l <= inicio and fim <= r, "atinge apenas parte da lacuna", a, b)
    exigir(novos == [(u, v)], "atribuição", novos)
    print(f"Decomposições: {len(divs)}. Direções no setor: {total}. Tetos alterados: {efetivos}.")
    print(f"Promoções que alcançam a lacuna: {novos}. Cobertura integral pelo único par.")


if __name__ == "__main__":
    conferir()
