"""Lados internos da nota de origem. Nenhuma dependência do corte de fonte 276."""
from math import gcd, isqrt
from inteiros import direcoes, exigir, intervalo


def conferir_escala(n_min, n_max, x, j_min, j_max):
    exigir(n_min <= n_max and n_min % 8 == n_max % 8 == 3, "extremos")
    exigir((x-1)**3 < n_min and n_max <= x**3, "corte variável")
    exigir(0 < j_min <= j_max and n_min > 10**54, "T ou índices")
    # Condições suficientes por potências sextas, preservando o sentido.
    exigir(4**6 * j_max**3 < n_min, "atraso não positivo")
    exigir(n_max < (4*(isqrt(j_min)+8))**6, "atraso de pelo menos oito")


def vizinha(u, v, sinal, x):
    """Se va-ub=eta, (va+ub)²=4uvab+1. Maximizamos va+ub na progressão."""
    b0 = (-sinal*pow(u, -1, v)) % v
    soma_max = isqrt(4*u*v*x+1)
    passos = (soma_max-sinal-2*u*b0)//(2*u*v)
    b = b0+passos*v
    a = (u*b+sinal)//v
    exigir(0 < b <= a <= 4*b and v*a-u*b == sinal and gcd(a, b) == 1,
           ("determinante ou setor", u, v, sinal, a, b))
    exigir(a*b <= x < (a+u)*(b+v), ("maximalidade", u, v, sinal))
    return a, b


def lados_pequenos(x):
    for u, v in direcoes(50**2-1):
        for sinal in (-1, 1):
            if (sinal < 0 and u == v) or (sinal > 0 and u == 4*v):
                continue
            a, b = vizinha(u, v, sinal, x)
            yield (u, v, sinal), (a, b)


def recuos(lado, par, x, j):
    u, v, sinal = lado
    a, b = par
    for d in range(7):
        r, s = a-d*u, b-d*v
        exigir(0 < s <= r <= 4*s and v*r-u*s == sinal and j < r*s <= x,
               ("recuo", lado, d, r, s))
        yield r, s


def faixa(par, n, altura):
    limites = intervalo(*par, n, altura, conferir=True)
    exigir(limites is not None, ("intervalo vazio", par, n, altura))
    return limites


def unidos(i, j):
    return i[0] <= j[1]+1 and j[0] <= i[1]+1
