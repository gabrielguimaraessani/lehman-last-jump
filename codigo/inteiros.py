"""Aritmética de (1), (2) e (5), sem arredondamentos binários."""
import json
from math import gcd, isqrt
from pathlib import Path

DADOS = Path(__file__).resolve().parents[1] / "dados"


def exigir(condicao, detalhe):
    if not condicao:
        raise ArithmeticError(detalhe)


def ler(nome):
    return json.loads((DADOS / nome).read_text(encoding="utf-8"))


def cubo_piso(n):
    """Maior x com x³ <= n, para n natural."""
    exigir(n >= 0, n)
    baixo, alto = 0, 1 << ((n.bit_length()+2)//3)
    while alto-baixo > 1:
        meio = (baixo+alto)//2
        if meio**3 <= n:
            baixo = meio
        else:
            alto = meio
    return baixo


def direcoes(x):
    for v in range(1, isqrt(x)+1):
        for u in range(v, min(4*v, x//v)+1):
            if gcd(u, v) == 1:
                yield u, v


def classe(k, n):
    if k % 2 == 0:
        return 2, 1
    r = k*n % 8
    if r % 4 == 1:
        return 4, 2
    return (8, 4) if r == 3 else (8, 0)


def ajustar(valor, passo, resto):
    return valor + (resto-valor) % passo


def teto(k, n, indice):
    """Estado à direita do índice. Para a igualdade em J>0 use indice=J-1."""
    base = isqrt(4*k*n-1)+1
    acrescimo = 1+isqrt(indice//k)
    return ajustar(base+acrescimo, *classe(k, n))


def intervalo(u, v, n, s, conferir=False):
    """Antes da interseção com o setor. None representa intervalo vazio."""
    discriminante = s*s-4*u*v*n
    if discriminante < 0:
        return None
    largura = isqrt(discriminante)
    esquerda, direita = -((largura-s)//(2*v)), (s+largura)//(2*v)
    if esquerda > direita:
        return None
    if conferir:
        def f(z):
            return v*z*z-s*z+u*n
        exigir(f(esquerda) <= 0 and f(direita) <= 0
               and f(esquerda-1) > 0 and f(direita+1) > 0, (u, v, n, s))
    return esquerda, direita


def primo_por_divisao(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n)+1))
