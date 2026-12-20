#!/usr/bin/env python3
"""Apêndice. Extensão da nota de origem, pp. 5–7. Não é usada pelos demais testes."""
from inteiros import classe, exigir, ler, teto
from local import conferir_escala, faixa, lados_pequenos, recuos, unidos, vizinha

P = (19, 10, 1)
F = (4, 1, -1)
DADOS = ler("caixa.json")
BASE = ler("testemunha.json")
X, N0 = BASE["X"], BASE["N0"]
M_MIN, M_MAX = DADOS["m_min"], DADOS["m_max"]
W, TROCA = DADOS["largura"], DADOS["ultimo_m_teto_baixo"]
j0, j1, j2 = DADOS["indices_j"]
J0, J1, J2 = 4*j0*j0, 190*j1*j1, 4*j2*j2


def entrada(m, t):
    return N0+8*(m*X+t)


def oposta_interna(par, l, h):
    """Majora a quadrática em m pelos dois extremos, após tirar 8m do teto."""
    a, b = par
    k = a*b
    exigir(J2 < k <= X and k*X**2 < entrada(M_MIN, -W), ("monotonicidade", par))
    corrigido = teto(k, entrada(h, -W), J0-1)-8*h
    inicio, fim = zip(*(faixa(par, entrada(m, W), corrigido+8*m) for m in (l, h)))
    exigir(max(inicio) <= min(fim), ("interseção vazia", par))
    return max(inicio), min(fim)


def auxiliar():
    total = 0
    pontes = set()
    for lado, par in lados_pequenos(X):
        if lado in (P, F):
            continue
        total += 1
        u, v, _ = lado
        amplitude = 50000 if lado == (8, 7, 1) else M_MAX-M_MIN
        for l in range(M_MIN, M_MAX+1, amplitude+1):
            h = min(M_MAX, l+amplitude)
            s = teto(u*v, entrada(l, -W), J0-1)
            ref = faixa((u, v), entrada(h, W), s)
            oposta = oposta_interna(par, l, h)
            if not unidos(ref, oposta):
                a, b = par
                exigir(0 < b-v <= a-u <= 4*(b-v), ("ponte", lado))
                meio = oposta_interna((a-u, b-v), l, h)
                exigir(unidos(ref, meio) and unidos(meio, oposta), ("cadeia", lado, l, h))
                pontes.add(lado)
    exigir(total == 2110 and pontes == {(2, 1, 1)}, (total, pontes))
    print("Lados auxiliares =", total, "ponte =", sorted(pontes))


def altura_fixa(k, l, h, i, j, altura):
    # Monotonicidade nas duas variáveis. Os índices já são estados à direita.
    exigir(teto(k, entrada(l, -W), i) == altura == teto(k, entrada(h, W), j),
           ("teto da âncora", k, l, h, i, j))


def preparar(lado):
    u, v, sinal = lado
    a, b = vizinha(u, v, sinal, X)
    s, c = teto(u*v, N0, J0-1), teto(a*b, N0, J0-1)
    if lado == F:
        altura_fixa(4, M_MIN, M_MAX, J0-1, J0-1, s)
        altura_fixa(4, M_MIN, M_MAX, J0, J2-1, s+2)
        altura_fixa(4, M_MIN, M_MAX, J2, J2, s+4)
        menor, maior = c-2, c
        ancora_maxima = s+2
    else:
        altura_fixa(190, M_MIN, TROCA, J0-1, J1-1, s)
        altura_fixa(190, M_MIN, TROCA, J1, J2, s+2)
        altura_fixa(190, TROCA+1, M_MAX, J0-1, J2, s+2)
        menor, maior = c, c+4
        ancora_maxima = s
    passo, resto = classe(a*b, N0)
    exigir(maior-menor == passo and menor % passo == resto, ("classe", lado))
    for d, (r, t) in enumerate(recuos(lado, (a, b), X, J2)):
        k = r*t
        exigir(k*X**2 < entrada(M_MIN, -W), ("monotonicidade", lado, d))
        minimo = teto(k, entrada(M_MAX, -W), J0-1)-8*M_MAX
        maximo = teto(k, entrada(M_MIN, W), J2)-8*M_MIN
        if d == 0:
            exigir(menor <= minimo <= maximo <= maior, ("dois níveis", lado))
        else:
            exigir(maximo+d*ancora_maxima <= menor, ("recuo positivo", lado, d))
    print("Lado =", lado, "vizinha =", (a, b), "s =", s, "c =", c)
    return (a, b), s, c


def fronteira(par, m, altura):
    """Último t com teto da vizinha <= altura+8m, sem restringir à caixa."""
    a, b = par
    exigir(altura+8*m > 1, "sinal para elevar ao quadrado")
    return ((altura+8*m-1)**2-4*a*b*entrada(m, 0))//(32*a*b)


def ponto(lado, par, altura, oposta):
    u, v, sinal = lado
    a, b = par
    z = sinal*(a*altura-u*oposta)
    p = sinal*(v*oposta-b*altura)
    exigir(z > 0 and p > 0, ("ponto não positivo", lado))
    return z, p


def lacuna(lado, par, z, p, n_min, n_max):
    """O sinal das duas desigualdades de posição é verificado em ambos os extremos."""
    u, v, sinal = lado
    a, b = par
    exigir(z*p < n_min, ("lado não aberto", lado, n_min))
    for n in (n_min, n_max):
        exigir(sinal*(v*z*z-u*n) > 0 and sinal*(a*n-b*z*z) > 0, ("posição", lado, n))


def contato(lado, par, altura, oposta, n_max):
    z, p = ponto(lado, par, altura, oposta)
    exigir(n_max <= z*p, ("sem contato", lado, n_max))


def classificar():
    vp, sp, cp = preparar(P)
    vf, sf, cf = preparar(F)
    # Um ponto de interseção das retas pode cair fora do arco. Nos tetos
    # altos, demonstramos a cobertura diretamente por intervalos internos.
    for lado, par, altura in ((P, vp, sp+2), (F, vf, sf+4)):
        ref = faixa(lado[:2], entrada(M_MAX, W), altura)
        oposta = oposta_interna(par, M_MIN, M_MAX)
        exigir(unidos(ref, oposta), ("cobertura no teto alto", lado))
    print("Tetos altos verificados por inclusão interna em toda a caixa.")
    contagem = [0, 0, 0]
    com_190 = com_origem = 0
    for m in range(M_MIN, M_MAX+1):
        n = entrada(m, 0)
        baixo, alto = n-8*W, n+8*W
        u = fronteira(vp, m, cp)
        v = fronteira(vf, m, cf-2)
        c_f, c_p = cf+8*m, cp+8*m

        # F. O maior teto oposto ainda deixa o primeiro estado aberto.
        z, p = ponto(F, vf, sf, c_f)
        lacuna(F, vf, z, p, baixo, alto)
        if v >= -W:
            z, p = ponto(F, vf, sf+2, c_f-2)
            lacuna(F, vf, z, p, baixo, n+8*min(W, v))
        if v < W:
            contato(F, vf, sf+2, c_f, alto)

        # P. No teto baixo o limiar depende de z*p.
        z, p = ponto(P, vp, sp, c_p)
        exigir((z*p-n) % 8 == 0, "integralidade de L")
        l = (z*p-n)//8+1
        if m <= TROCA:
            if u < W:
                contato(P, vp, sp, c_p+4, alto)
            inicio, fim = max(l, -W), min(u, W)
            if inicio <= fim:
                lacuna(P, vp, z, p, n+8*inicio, n+8*fim)
            if min(u, W, l-1) >= -W:
                exigir(n+8*min(u, W, l-1) <= z*p, "contato na faixa baixa")
        # Prioridade de J2 sobre J1. Os comprimentos incluem as duas pontas.
        dois = max(0, min(W, v)+W+1)
        a, b = max(-W, v+1, l), min(W, u)
        um = max(0, b-a+1) if m <= TROCA else 0
        zero = 2*W+1-um-dois
        exigir(zero >= 0, ("partição", m))
        for i, quantidade in enumerate((zero, um, dois)):
            contagem[i] += quantidade
        com_190 += int(um > 0)
        com_origem += int(um > 0 and a <= 0 <= b)
        if m == 0:
            print("Faixa de 190 para m = 0 =", (a, b))
            exigir(a <= -(2**52) and b >= 2**52, "progressão da nota de origem")
    exigir(contagem == DADOS["contagens"], contagem)
    exigir(sum(contagem) == (M_MAX-M_MIN+1)*(2*W+1), "tamanho da caixa")
    exigir((com_190, com_origem) == (296707, 277711), (com_190, com_origem))
    print("Valores de m =", M_MAX-M_MIN+1, "com 190 =", com_190, "incluindo t=0 =", com_origem)
    print("Contagens J0, J1, J2 =", contagem)
    print("Entradas distintas =", sum(contagem))


if __name__ == "__main__":
    exigir(X > 2*W and J0 < J1 < J2 and J1 == BASE["J"], "parâmetros")
    conferir_escala(entrada(M_MIN, -W), entrada(M_MAX, W), X, J0, J2)
    auxiliar()
    classificar()
    print("OK. Classificação finita do apêndice.")
