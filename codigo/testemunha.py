#!/usr/bin/env python3
"""Notas V, pp. 3–5. Cobertura e exclusão em pq e em toda a progressão."""
from inteiros import direcoes, exigir, ler, teto
from local import conferir_escala, faixa, lados_pequenos, recuos, unidos

ALVO = (19, 10, 1)


def verificar(dados, menor, maior):
    x, j = dados["X"], dados["J"]
    conferir_escala(menor, maior, x, j, j)

    def interno(par, promover=False):
        k = par[0]*par[1]
        return faixa(par, maior, teto(k, menor, j if promover else j-1))

    def externo(par):
        k = par[0]*par[1]
        # Com os recuos maiores que J, o teto de cada oposta é o mesmo
        # em ambos os estados. Usamos o maior no teste de necessidade.
        return faixa(par, menor, teto(k, maior, j-1 if par == ALVO[:2] else j))

    ancoras = set()
    pontes = []
    total = 0
    vizinho = None
    for lado, par in lados_pequenos(x):
        total += 1
        u, v, _ = lado
        ancoras.add((u, v))
        if lado == ALVO:
            vizinho = par
        ref = interno((u, v), promover=(lado == ALVO))
        oposta = interno(par)
        if not unidos(ref, oposta):
            a, b = par
            exigir(0 < b-v <= a-u <= 4*(b-v), ("ponte fora do setor", lado))
            ponte = interno((a-u, b-v))
            exigir(unidos(ref, ponte) and unidos(ponte, oposta), ("cadeia", lado))
            pontes.append(lado)
    exigir(len(ancoras) == 1057 and total == 2112 and pontes == [(2, 1, 1)],
           (len(ancoras), total, pontes))
    exigir(vizinho == tuple(dados["vizinha"]), vizinho)
    print("C. Âncoras =", len(ancoras), "lados =", total, "diretos =", total-len(pontes),
          "ponte d=1 =", pontes)
    print("Vizinha à direita de 19/10 =", vizinho)
    anterior = dados["teto_anterior"]
    for n in (menor, maior):
        exigir((teto(190, n, j-1), teto(190, n, j)) == (anterior, anterior+2),
               ("tetos de 190", n))
    print("S- =", anterior, "S+ =", anterior+2)

    a, b = vizinho
    u, v, _ = ALVO
    inicio = externo((u, v))[1]+1
    esquerdas = []
    for d, par in enumerate(recuos(ALVO, vizinho, x, j)):
        k = par[0]*par[1]
        exigir(teto(k, maior, j-1) == teto(k, maior, j), ("salto simultâneo", d))
        esquerda = externo(par)[0]
        esquerdas.append(esquerda)
        print("d =", d, "par =", par, "K =", k, "início externo =", esquerda)
    fim = min(esquerdas)-1
    melhor = esquerdas.index(fim+1)
    exigir(inicio <= fim and maior < inicio**2 and fim**2 <= 4*menor, "domínio")
    exigir(v*inicio**2 > u*maior and b*fim**2 < a*menor, "posição no arco")
    novo = interno((u, v), promover=True)
    exigir(novo[0] <= inicio <= fim <= novo[1], "novo teto insuficiente")
    print("D. Lacuna =", (inicio, fim), "comprimento =", fim-inicio+1,
          "menor borda em d =", melhor)
    if menor == maior:
        exigir(melhor == 2 and fim-inicio+1 == dados["faltam_pq"], "contagem em pq")
        exigir(inicio == dados["comum"][0], "testemunha no semiprimo")
        # Substituição explícita nas oito quadráticas, com as opostas promovidas.
        for r, s in [(u, v), *recuos(ALVO, vizinho, x, j)]:
            altura = teto(r*s, menor, j-1 if (r, s) == (u, v) else j)
            exigir(s*inicio**2-altura*inicio+r*menor > 0, ("testemunha", r, s))
    else:
        exigir([inicio, fim] == dados["comum"] and fim-inicio+1 == 3473533,
               "segmento comum")


def main():
    e = ler("testemunha.json")
    n, n0, j = e["N"], e["N0"], e["J"]
    exigir(n == e["p"]*e["q"] == n0+8*e["t"] and abs(e["t"]) <= 2**52, "produto")
    exigir(j == 190*e["j"]**2 and n.bit_length() == 185, "índice ou tamanho")
    exigir([par for par in direcoes(190) if par[0]*par[1] == 190] == [ALVO[:2]],
           "unicidade do par de produto 190")
    print("X =", e["X"], "J =", j, "j =", e["j"], "N mod 8 =", n % 8)
    print("Semiprimo N =", n)
    verificar(e, n, n)
    print("Progressão N0+8t, |t| <= 2^52")
    verificar(e, n0-2**55, n0+2**55)
    print("OK. Cobertura com promoção isolada e lacuna com 190 congelado.")


if __name__ == "__main__":
    main()
