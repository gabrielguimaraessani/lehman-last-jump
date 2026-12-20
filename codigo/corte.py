#!/usr/bin/env python3
"""nota de origem (fonte 276). Compara (13)–(15) e conta as consultas. Sem dados externos."""
from collections import defaultdict
from fractions import Fraction as Q
from math import gcd, isqrt

ESCALA = 10**16
R2 = Q(125, 24)
R_MIN, R_MAX = Q(44, 100), Q(54, 100)
# O verificador rejeita qualquer caso não listado, inclusive na cauda.
# (u,v,sinal,m) -> (limite inferior estrito para Z, limite superior ou None)
LINHAS = {
    (25, 8, -1, 1): (Q("20.20"), None),
    (25, 8, +1, 0): (Q("18.56"), Q("18.776")),
    (21, 10, +1, 0): (Q("20.18"), Q("20.49")),
    (15, 14, +1, 0): (Q("20.37"), Q("20.775")),
    (19, 13, -1, 0): (Q("20.83"), None),
}
CAUDA = (25, 8, -1, 1)


def exigir(teste, contexto):
    if not teste:
        raise ArithmeticError(contexto)


def raiz(x):
    """Intervalo racional fechado contendo a raiz exata, também para quadrados."""
    x = Q(x)
    a = isqrt(x.numerator * ESCALA**2 // x.denominator)
    return Q(a, ESCALA), Q(a + 1, ESCALA)


def lados(limite):
    for v in range(1, isqrt(limite) + 1):
        for u in range(v, min(4*v, limite // v) + 1):
            if gcd(u, v) == 1:
                if u > v:
                    yield u, v, -1
                if u < 4*v:
                    yield u, v, 1


def fase(u, v, sinal):
    # Resolução por enumeração no pequeno intervalo fundamental.
    k = u*v
    opcoes = [w for w in range(2*k)
              if (w-sinal) % (2*u) == 0 and (w+sinal) % (2*v) == 0]
    exigir(len(opcoes) == 1, (u, v, sinal, opcoes))
    return Q(opcoes[0], 2*k)


def ha_contato(k, j, b, r):
    """Verdadeiro só se a falha estrita de contato é impossível até r."""
    zeta_inf, _ = raiz((4*j+b)**2 - Q(1, 4*k*k))
    esquerda = zeta_inf * raiz(j)[0] + raiz(zeta_inf)[0]
    direita = 4 * (j+r) * raiz(j+r)[1]
    return esquerda >= direita


def enumerar():
    restantes = defaultdict(list)
    cauda = []
    for u, v, sinal in lados(282):
        k = u*v
        if k <= 190:
            continue
        beta = fase(u, v, sinal)
        s_inf, s_sup = raiz(Q(k, 2))
        for m in range(3):
            chave = (u, v, sinal, m)
            b = m + beta
            teto = min((b+1)/4, R2 / s_inf, R_MAX)
            if teto <= max(R_MIN, b/4):
                continue
            # (14) cobre todos os j >= 100 de uma só vez, mesmo sem a fase f.
            piso = (b + 2 - Q(1, 10**5) - Q(3, 200)*R_MAX**2)/6
            if piso < teto:
                exigir(chave == CAUDA and 40*piso > LINHAS[CAUDA][0], chave)
                cauda.append(chave)
            for j in range(1, 100):
                # O piso é exato. Só o restante da raiz é encerrado por fora.
                parte_inteira = isqrt(j*j*k // 2)
                f_inf, f_sup = (x - parte_inteira for x in raiz(Q(j*j*k, 2)))
                r_sup = min(teto, (R2 - f_inf)/s_inf)
                if r_sup <= max(R_MIN, b/4) or ha_contato(k, j, b, r_sup):
                    continue
                exigir(chave in LINHAS and (j == 1 or chave == CAUDA), (chave, j))
                z_min, z_max = LINHAS[chave]
                # Se 4(rs+f) <= z_min então r <= teste. Isso daria contato.
                teste = (z_min/4 - f_inf)/s_inf
                exigir(ha_contato(k, j, b, teste), (chave, j, "Z inferior"))
                exigir(z_min+4 > 4*R2, "piso de j_2")
                if z_max is not None:
                    exigir((b+1)*s_sup + 4*f_sup < z_max, (chave, "Z superior"))
                if chave in (CAUDA, (21, 10, 1, 0), (15, 14, 1, 0)):
                    exigir(raiz(2)[0]*(z_min/4-f_sup) > Q("6.76"), "classes 1 e 5")
                restantes[chave].append(j)

    exigir(set(restantes) == set(LINHAS) and cauda == [CAUDA], (restantes, cauda))
    print("A. Linhas após (13), para j de 1 a 99")
    for chave, (z_min, z_max) in LINHAS.items():
        js = restantes[chave]
        print(chave, "quantidade =", len(js), "extremos =", (min(js), max(js)),
              "Z inferior e superior (frações) =", str(z_min), str(z_max or "—"))
    print("Cauda j >= 100. Única classe retida por (14) =", cauda[0])
    # A vizinha extra do último caso tem o peso A*zeta da seção 5.2.
    u, v, a, b = 15, 14, 89, 83
    exigir(v*a-u*b == 1 and a*b == 7387, "vizinha de 15/14")
    deslocamento = Q(v*a+u*b, 2*u*v) - 4
    exigir(ha_contato(u*v, 1, deslocamento, R_MAX), "contato 89/83")
    print("Contato com 89/83 confirmado no extremo r = 54/100.")


def blocos(residuo):
    """Parte B. O último N do bloco é o último da classe até o limite comum."""
    inferior, superior = 7380**3, 7386**3
    n = inferior + 1 + (residuo-inferior-1) % 8
    n_blocos = quantidade = 0
    minimo = None
    k = 119*59
    while n <= superior:
        a = 1+isqrt(8*n-1)
        b = 1+isqrt(4*k*n-1)
        ultimo = min(superior, a*a//8, b*b//(4*k))
        ultimo -= (ultimo-residuo) % 8
        exigir(n <= ultimo and n % 8 == residuo, (n, ultimo))
        exigir((a-1)**2 < 8*n <= 8*ultimo <= a*a, "bloco a")
        exigir((b-1)**2 < 4*k*n <= 4*k*ultimo <= b*b, "bloco b")
        # Classes calculadas pelo produto, sem assumir a ordem dos resíduos.
        ref = (a+11) | 1
        classe = {3: 4, 7: 0}[(k*n) % 8]
        oposta = b+1+(classe-b-1) % 8
        fim_ref = (ref + isqrt(ref*ref-8*n))//2
        inicio_oposta = -((isqrt(oposta*oposta-4*k*n)-oposta)//118)
        falta = inicio_oposta - fim_ref - 1
        exigir(falta >= 1, (n, ultimo, falta))
        # O mesmo inteiro é livre e está entre os centros no bloco inteiro.
        z = fim_ref+1
        exigir(z*z > 2*ultimo and 59*z*z < 119*n, (n, "posição"))
        exigir(z*z - ref*z + 2*n > 0 and 59*z*z - oposta*z + 119*n > 0,
               (n, "substituição"))
        minimo = falta if minimo is None else min(falta, minimo)
        quantidade += 1+(ultimo-n)//8
        n_blocos += 1
        n = ultimo+8
    previsto = (superior-residuo)//8 - (inferior-residuo)//8
    exigir(quantidade == previsto == 122644557 and n_blocos == 131781,
           (residuo, quantidade, n_blocos))
    print("B. N mod 8 =", residuo, "blocos =", n_blocos, "inteiros =", quantidade,
          "mínimo de L-U-1 no início dos blocos =", minimo)


def consultas():
    lista = list(lados(190))
    ancoras = {(u, v) for u, v, _ in lista}
    produtos = {u*v for u, v in ancoras}
    impares = sum(u*v % 2 for u, v, _ in lista)
    pares = len(lista)-impares
    custo = 2*impares + 3*pares
    exigir((len(ancoras), len(produtos), len(lista), impares, pares, custo)
           == (83, 75, 164, 53, 111, 439), "contagem local")
    print("Âncoras =", len(ancoras), "produtos =", len(produtos), "lados =", len(lista))
    print("Lados ímpares =", impares, "pares =", pares, "máximo de consultas =", custo)


if __name__ == "__main__":
    enumerar()
    for classe_n in (3, 7):
        blocos(classe_n)
    consultas()
    print("OK. Parte finita de fonte 276. As reduções analíticas estão nas seções 3–5.")
