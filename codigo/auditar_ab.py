"""Segunda via das seções 5.2 e 5.3. Apenas inteiros e frações, sem arquivos de entrada."""
from collections import defaultdict
from fractions import Fraction as Q
from math import gcd, isqrt

# Colunas da tabela da seção 5.2. Consultadas somente depois de agrupar os casos.
TABELA = {
    (25, 8, -1, 1): (Q("20.20"), None),
    (25, 8, 1, 0): (Q("18.56"), Q("18.776")),
    (21, 10, 1, 0): (Q("20.18"), Q("20.49")),
    (15, 14, 1, 0): (Q("20.37"), Q("20.775")),
    (19, 13, -1, 0): (Q("20.83"), None),
}


def exigir(teste, *motivo):
    if not teste:
        raise ArithmeticError(motivo)


def contato(d, j, y):
    """d = zeta², y = (j+r)². Inclui igualdade no contato, sem calcular radicais."""
    exigir(d > 0 and j >= 1 and y > 0, "domínio da quarta potência")
    a = j * d
    w = 256 * y**3 - a**2 - d
    if w <= 0 or w**2 <= 36 * a**2 * d:
        return True
    # Aqui w > 6a sqrt(d), de modo que as duas quadraturas são reversíveis.
    return (w**2 + 4 * a**2 * d)**2 <= (12 * w * a + 16 * a * (a**2 + d))**2 * d


def deslocamento(u, v, eta, m):
    # w = eta + 2u i. A segunda congruência equivale a ui = -eta (mod v).
    i = (-eta * pow(u, -1, v)) % v
    w = (eta + 2 * u * i) % (2 * u * v)
    exigir((w - eta) % (2 * u) == (w + eta) % (2 * v) == 0, "CRT")
    return m + Q(w, 2 * u * v)


def enumerar():
    sobreviventes = defaultdict(list)
    cauda = {}
    direcoes = 0
    tentativas = 0
    for k in range(191, 283):
        s2 = Q(k, 2)
        for v in range(1, isqrt(k) + 1):
            u, resto = divmod(k, v)
            if resto or u > 4 * v or gcd(u, v) != 1:
                continue
            direcoes += 1
            for eta in (-1, 1):
                exigir(v < u < 4 * v, "lado exterior")
                for m in range(3):
                    chave = u, v, eta, m
                    b = deslocamento(*chave)
                    piso = max(Q("0.44"), b / 4)
                    teto = min(Q("0.54"), (b + 1) / 4)
                    piso_cauda = max(piso, (b + 2 - Q(1, 10**5) - Q(3, 200) * Q("0.54")**2) / 6)
                    if piso_cauda < teto and piso_cauda**2 * s2 < Q(125, 24)**2:
                        cauda[chave] = piso_cauda
                    for j in range(1, 100):
                        tentativas += 1
                        l = isqrt(k * j * j // 2)
                        y = min((j + teto)**2, (l + Q(125, 24))**2 / s2)
                        if (j + piso)**2 >= y:
                            continue
                        d = (4 * j + b)**2 - Q(1, 4 * k**2)
                        if not contato(d, j, y):
                            sobreviventes[chave].append(j)
    print(f"A: {direcoes} direções, {tentativas} quíntuplas (u,v,sinal,m,j) antes dos testes.")
    exigir(sobreviventes.keys() == TABELA.keys(), "linhas da tabela", sobreviventes)
    exigir(list(cauda) == [(25, 8, -1, 1)], "cauda", cauda)
    for chave, (inferior, superior) in TABELA.items():
        u, v, eta, m = chave
        b, k = deslocamento(*chave), u * v
        s2 = Q(k, 2)
        indices = sobreviventes[chave]
        exigir(indices == (list(range(1, 100)) if chave in cauda else [1]), "índices", chave)
        exigir(inferior + 4 > Q(125, 6), "identificação de j_2")
        for j in indices:
            l = isqrt(k * j * j // 2)
            d = (4 * j + b)**2 - Q(1, 4 * k**2)
            exigir(contato(d, j, (l + inferior / 4)**2 / s2), "limite inferior", chave, j)
            if superior is not None:
                exigir((j + (b + 1) / 4)**2 * s2 < (l + superior / 4)**2, "limite superior")
            if chave in ((25, 8, -1, 1), (21, 10, 1, 0), (15, 14, 1, 0)):
                # sqrt(2)*(l + Z_min/4) > 6,76 + j sqrt(k).
                sobra = 2 * (l + inferior / 4)**2 - Q("6.76")**2 - j**2 * k
                exigir(sobra > 0 and sobra**2 > 4 * Q("6.76")**2 * j**2 * k, "classes 1 e 5")
        if chave in cauda:
            exigir(s2 == 100 and 40 * cauda[chave] > inferior, "Z na cauda")
        print(f"  {chave}: j de {indices[0]} a {indices[-1]}, cauda = {chave in cauda}.")
    exigir(14 * 89 - 15 * 83 == 1 and contato(Q(89 * 83, 15 * 14), 1, Q("1.54")**2),
           "contato de 89/83")
    print("Limites de Z e contato de 89/83 conferidos por quadraturas exatas.")


def cercar(radicando):
    escala = 10**14
    a = isqrt(radicando * escala**2)
    exigir(a**2 < radicando * escala**2 < (a + 1)**2, "cerca", radicando)
    print(f"  Piso de 10^14 sqrt({radicando}) = {a}.")
    return Q(a, escala), Q(a + 1, escala)


def exclusao_direta():
    """B sem subdivisões. As comparações valem para todo t = sqrt(N) > 633993."""
    print("B: comparação uniforme para a interseção z = 119s - 2c.")
    t = 633993
    exigir(t**2 < 7380**3 and 119 - 2 * 59 == 1, "limiar ou determinante")
    r0, r1 = cercar(8)
    w0, w1 = cercar(4 * 119 * 59)
    u0, u1 = 119 * r0 - 2 * w1, 119 * r1 - 2 * w0
    v0, v1 = w0 - 59 * r1, w1 - 59 * r0
    # 119e-2f é positivo e f-59e é negativo em todo o retângulo.
    zmin, zmax = Q("1.417"), Q("1.42")
    pmin, pmax = Q("0.7043"), Q("0.706")
    exigir(119 * 11 > 2 * 9 and 9 < 59 * 11, "sinais")
    exigir(zmin < u0 < u1 < zmax - Q(119 * 13 - 2, t), "posição de z")
    exigir(pmin + Q(59 * 13 - 1, t) < v0 < v1 < pmax, "posição de p'")
    exigir(zmin**2 > 2 and 59 * zmax**2 < 119, "arco")
    exigir(119 * pmin > 59 * zmax and zmin > 2 * pmax, "derivadas em e e f")
    b, d = 119 * 13 - 2 * 9, 9 - 59 * 13
    alfa, beta = Q(445089, 10**11), Q(464988, 10**5)
    exigir(b == 1529 and d == -758 and -b * d == 1158982, "canto")
    exigir(1 - u1 * v1 > alfa and b * v1 + d * u0 < beta, "coeficientes")
    valor = alfa * t**2 - beta * t - b * d
    derivada = 2 * alfa * t - beta
    exigir(alfa > 0 and derivada > 0 and valor > 13, "quadrática")
    print(f"  Em {t}: minorante = {valor}, derivada = {derivada}.")
    print("  Para N > 7380³ e os dois tetos indicados, N - z p' > 13.")


if __name__ == "__main__":
    enumerar()
    exclusao_direta()
    print("A e B conferidos. A redução às cinco linhas e à primeira borda requer a prova em prosa.")
