#!/usr/bin/env python3
"""X1–X4. Enumeração completa com contagem por K e ablação por produto."""
from collections import Counter
from fractions import Fraction
from math import isqrt
from inteiros import (ajustar, classe, cubo_piso, direcoes, exigir, intervalo,
                      ler, primo_por_divisao, teto)


def limite(n, c, subir):
    c = Fraction(c)
    valor = n*c**3
    piso = cubo_piso(valor.numerator // valor.denominator)
    return piso + int(subir and piso**3 < valor)


def indice_alpha(n, alpha):
    # J é o maior inteiro estritamente menor que t. Cuidado com cubos exatos.
    cubo = n*Fraction(alpha)**6
    return cubo_piso((cubo.numerator-1)//cubo.denominator)


def medir(n, x, indice, *, promover=(), ponto_a_ponto=False):
    """Para as chaves em promover use indice+1. None seleciona quatro camadas."""
    lo, hi = isqrt(n)+1, isqrt(4*n)
    alturas = {}
    faixas = []
    testes = pares = 0
    pontos = set()
    for u, v in direcoes(x):
        pares += 1
        k = u*v
        if k not in alturas:
            passo, resto = classe(k, n)
            primeiro = ajustar(isqrt(4*k*n-1)+1, passo, resto)
            s = primeiro+3*passo if indice is None else teto(k, n, indice+(k in promover))
            exigir(s >= primeiro and (s-primeiro) % passo == 0, "progressão")
            alturas[k] = s
            testes += 1+(s-primeiro)//passo
        s = alturas[k]
        if ponto_a_ponto:
            pontos.update(z for z in range(lo, hi+1) if v*z*z-s*z+u*n <= 0)
        faixa = intervalo(u, v, n, s)
        if faixa is not None:
            a, b = max(lo, faixa[0]), min(hi, faixa[1])
            if a <= b:
                faixas.append((a, b))
    inicio = lo
    livres = []
    for a, b in sorted(faixas):
        if a > inicio:
            livres.append([inicio, a-1])
        inicio = max(inicio, b+1)
    if inicio <= hi:
        livres.append([inicio, hi])
    if ponto_a_ponto:
        exigir(set(range(lo, hi+1))-pontos ==
               {z for a, b in livres for z in range(a, b+1)}, "checagem direta")
    resumo = dict(X=x, K=len(alturas), pares=pares, testes=testes,
                  descobertos=sum(b-a+1 for a, b in livres), fossos=len(livres),
                  primeiro_fosso=livres[:1])
    return resumo, alturas


def comparar(calculado, esperado):
    for campo, valor in calculado.items():
        exigir(esperado[campo] == valor, (campo, valor, esperado))


def fronteiras():
    dados = ler("convencoes.json")
    item = dados["limiar"]
    n = item["N"]
    exigir(n == 60000011*75000017 and (isqrt(n)+1, isqrt(4*n)) == (67082054, 134164106),
           "entrada X1")
    print("X1. N =", n)
    for teste in dados["amostra"] + dados["arredondamento"]:
        alpha = teste["alpha"]
        subir = teste.get("teto", False)
        x = limite(n, teste["c"], subir)
        j = None if alpha is None else indice_alpha(n, alpha)
        resumo, _ = medir(n, x, j)
        comparar(resumo, teste)
        print("c =", teste["c"], "teto" if subir else "piso",
              "alpha =" if alpha else "quatro camadas", alpha or "", "X =", x,
              "testes =", resumo["testes"], "livres =", resumo["descobertos"],
              "lacunas =", resumo["fossos"])
    x, j = limite(n, item["c"], False), item["J"]
    exigir(j == 97**2, "índice X2")
    antes, a = medir(n, x, j-1)
    depois, b = medir(n, x, j)
    comparar(antes, item["antes"])
    comparar(depois, item["depois"])
    mudam = {k: [a[k], b[k]] for k in a if a[k] != b[k]}
    exigir(mudam == {1: dados["bordas"]}, mudam)
    print("X2. J =", j, "na igualdade =", antes, "à direita =", depois)
    print("Mudanças (K, tetos antigo e novo) =", mudam)


def contraexemplo():
    dados = ler("controle_fronteira.json")
    exigir(len(dados) == 96 and len({r["N"] for r in dados}) == 47, "amostra X3")
    falhas = Counter()
    total_por_c = Counter()
    semiprimos = set()
    for r in dados:
        n, c = r["N"], r["c"]
        p, q = r["p"], r["q"]
        exigir(p*q == n and p != q and primo_por_divisao(p) and primo_por_divisao(q),
               ("semiprimo", n))
        exigir(p.bit_length() == q.bit_length() == r["m"], ("bits", n))
        semiprimos.add(n)
        exigir(4*Fraction(c)*Fraction(r["alpha"]) == 1, "nível de fronteira")
        x = limite(n, c, False)
        resultado, _ = medir(n, x, indice_alpha(n, r["alpha"]),
                             ponto_a_ponto=(r["m"] == 6))
        comparar(resultado, r)
        total_por_c[c] += 1
        if resultado["fossos"]:
            falhas[c, r["m"]] += 1
        if n == 2419 and c == "1/5":
            exigir(resultado["primeiro_fosso"] == [[93, 98]] and x == 2, "X3")
            print("X3. N =", n, "domínio =", (isqrt(n)+1, isqrt(4*n)), resultado)
    exigir(2419 in semiprimos and total_por_c == {"1": 48, "1/5": 48}
           and falhas == {("1/5", 6): 8}, (total_por_c, falhas))
    print("Registros =", len(dados), "N distintos =", len(semiprimos),
          "falhas por (c, bits do fator) =", dict(falhas))
    return semiprimos


def ablacoes(semiprimos):
    limiares = ler("limiares.json")
    referencia = {r["N"]: r for r in ler("isolar.json")}
    exigir(len(limiares) == len(referencia) == 16, "amostra X4")
    exigir({r["N"] for r in limiares} == set(referencia) <= semiprimos, "chaves X4")
    contagens = {42: Counter(), 52: Counter()}
    print("X4. N, J, produtos alterados, suficientes, necessários")
    for r in limiares:
        n, j = r["N"], r["J"]
        exigir(r["teto"] and r["c"] == "1", n)
        x = limite(n, "1", True)
        antes, a = medir(n, x, j-1)
        depois, b = medir(n, x, j)
        comparar(antes, r["antes"])
        comparar(depois, r["depois"])
        exigir(antes["descobertos"] > 0 and depois["descobertos"] == 0, (n, j))
        mudam = sorted(k for k in a if a[k] != b[k])
        exigir(mudam == r["K_do_degrau"], (n, mudam))
        suficientes, necessarios = [], []
        for k in mudam:
            so_um, _ = medir(n, x, j-1, promover={k})
            sem_um, _ = medir(n, x, j-1, promover=set(mudam)-{k})
            if not so_um["fossos"]:
                suficientes.append(k)
            if sem_um["fossos"]:
                necessarios.append(k)
        obtido = dict(N=n, J=j, mudam=mudam, sozinhos_suficientes=suficientes,
                      necessarios=necessarios, buracos_antes=antes["descobertos"])
        exigir(obtido == referencia[n], (obtido, referencia[n]))
        exigir(len(suficientes) == 1 and suficientes == necessarios, (n, suficientes))
        bits = n.bit_length()
        exigir(bits in (41, 42, 51, 52), bits)
        contagens[42 if bits <= 42 else 52].update(suficientes)
        print(n, j, mudam, suficientes, necessarios)
    exigir(contagens == {42: {1: 3, 2: 3, 3: 2}, 52: {1: 4, 2: 4}}, contagens)
    for bits, totais in contagens.items():
        print("Bits", bits-1, "a", bits, "contagem por K =", dict(sorted(totais.items())))


if __name__ == "__main__":
    fronteiras()
    ablacoes(contraexemplo())
    print("OK. X1–X4 conferidos nas convenções indicadas.")
