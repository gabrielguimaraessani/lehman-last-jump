"""Inverte os lados de U2 para pq e só então confere a nota de origem. Python >= 3.10."""
import argparse
import csv
import io
import json
from math import gcd, isqrt, prod
from pathlib import Path

DADOS = Path(__file__).resolve().parents[1] / "dados"
LIMITE_PESO = 50  # seção 6.2, por contato dos arcos grandes
RAIO = 2**52


def exigir(condicao, *contexto):
    if not condicao:
        raise ValueError(contexto)


def ler(nome):
    return json.loads((DADOS / nome).read_text(encoding="utf-8"))


def certificar_primos(p, q):
    """Percorre de cima para baixo. Os filhos devem ser menores que o pai."""
    arvore = ler("pratt.json")
    nos = {linha["m"]: linha for linha in arvore}
    exigir(len(nos) == len(arvore) and 2 not in nos, "nó repetido ou base indevida")
    provados = {2}
    testes = 0

    def provar(m):
        nonlocal testes
        if m in provados:
            return
        exigir(m > 2 and m in nos, "filho ausente", m)
        filhos = nos[m]["fatores"]
        base = nos[m]["base"]
        exigir(prod(filhos) == m - 1 and 1 < base < m, "antecessor ou base", m)
        exigir(pow(base, m - 1, m) == 1, "potência total", m)
        for r in sorted(set(filhos)):
            exigir(2 <= r < m, "ordem dos filhos", m, r)
            provar(r)
            residuo = pow(base, (m - 1) // r, m)
            exigir(gcd(residuo - 1, m) == 1, "ordem insuficiente", m, r)
            testes += 1
        provados.add(m)

    provar(p)
    provar(q)
    exigir(provados == set(nos) | {2}, "nós fora das duas árvores")
    print(f"Primalidade: {len(nos)} nós além de 2, {testes} pares (nó, divisor primo distinto) testados.")


def corte(n):
    """Primeiro x com x³ >= n."""
    baixo, alto = 0, 1 << ((n.bit_length() + 2) // 3)
    while alto - baixo > 1:
        meio = (baixo + alto) // 2
        if meio**3 < n:
            baixo = meio
        else:
            alto = meio
    exigir((alto - 1)**3 < n <= alto**3, "corte de produto", n)
    return alto


def produto(par):
    return par[0] * par[1]


def classe(n, k):
    # Forma única da tabela (1). A classe é 1+kN módulo o passo.
    passo = gcd(8, 2 * (1 + k * n))
    return passo, (1 + k * n) % passo


def ajustar(n, k, minimo):
    passo, resto = classe(n, k)
    s = minimo + (resto - minimo) % passo
    exigir(s - passo < minimo <= s and s % passo == resto, "classe", n, k, s)
    return s


def origem(n, k):
    return 1 + isqrt(4 * k * n - 1)


def incremento(k, indice, depois=False):
    # Menor i com k i² >= índice. Na igualdade exata o estado posterior soma um.
    i = isqrt((indice + k - 1) // k)
    if k * i * i < indice:
        i += 1
    exigir(k * (i - 1)**2 < indice <= k * i**2, "degrau", k, indice)
    return i + int(depois and k * i**2 == indice)


def teto(par, n, indice, depois=False):
    k = produto(par)
    return ajustar(n, k, origem(n, k) + incremento(k, indice, depois))


def quadratica(par, n, s, z):
    u, v = par
    return (v * z - s) * z + u * n


def ponta(par, n, s, sentido):
    """Busca por sinal, sem a fórmula das raízes. Retorna o último inteiro dentro."""
    v = par[1]
    dentro = s // (2 * v)
    fora = 0 if sentido == -1 else s // v + 1
    exigir(quadratica(par, n, s, dentro) <= 0 < quadratica(par, n, s, fora),
           "intervalo sem o ponto inicial da bisseção", par, n, s)
    while abs(fora - dentro) > 1:
        meio = (dentro + fora) // 2
        if quadratica(par, n, s, meio) <= 0:
            dentro = meio
        else:
            fora = meio
    exigir(fora == dentro + sentido, "orientação", par, dentro, fora)
    return dentro


def pequenas():
    maximo = LIMITE_PESO**2 - 1
    for v in range(1, isqrt(maximo) + 1):
        for u in range(v, min(4 * v, maximo // v) + 1):
            if gcd(u, v) == 1:
                yield u, v


def opostas(ancora, eta, x):
    """Maximiza b usando (va+ub)² = 1+4uvab, depois recua na base unimodular."""
    u, v = ancora
    limite = (isqrt(1 + 4 * u * v * x) - eta) // (2 * u)
    b = next(b for b in range(limite, limite - v, -1) if (u * b + eta) % v == 0)
    a = (u * b + eta) // v
    exigir(a * b <= x < (a + u) * (b + v), "vizinha não maximal", ancora, eta)
    lista = []
    for d in range(7):
        c, e = a - d * u, b - d * v
        exigir(0 < e <= c <= 4 * e and gcd(c, e) == 1, "setor", c, e)
        exigir(v * c - u * e == eta and abs(a * e - b * c) == d, "determinante", d)
        exigir(x < 4 * c * e and c * e <= x, "peso da oposta", d)
        lista.append((c, e))
    return lista


def lados(x):
    for u, v in pequenas():
        for eta in (-1, 1):
            if (eta < 0 and u == v) or (eta > 0 and u == 4 * v):
                continue
            yield (u, v), eta, opostas((u, v), eta, x)


def no_arco(ancora, vizinha, eta, n, z):
    u, v = ancora
    a, b = vizinha
    return (n < z * z <= 4 * n and eta * (v * z * z - u * n) > 0
            and eta * (a * n - b * z * z) > 0)


def inverter(n, x):
    """Dados apenas N e seu corte X, calcula o índice de cada lado."""
    exigir(n > 10**54 and n % 2, "domínio da redução")
    linhas = []
    for ancora, eta, lista in lados(x):
        # Na coordenada eta*z avançamos sempre no sentido crescente.
        inicios = []
        for par in lista:
            k = produto(par)
            s = ajustar(n, k, origem(n, k) + 1)
            inicios.append(eta * ponta(par, n, s, -eta))
        inicio = min(inicios)
        z = eta * (inicio - 1)
        # Nestas instâncias todos os lados deixam algum inteiro para a âncora.
        exigir(no_arco(ancora, lista[0], eta, n, z), "inteiro extremo", ancora, eta, z)
        u, v = ancora
        k = u * v
        minimo = v * z + (u * n + z - 1) // z
        s = ajustar(n, k, minimo)
        passo = classe(n, k)[0]
        exigir(quadratica(ancora, n, s, z) <= 0 < quadratica(ancora, n, s - passo, z),
               "altura mínima", ancora, z)
        j = max(0, s - passo - origem(n, k))
        linhas.append((k * j**2, ancora, eta, lista, inicios.index(inicio), z, s, j))
    linhas.sort(reverse=True)
    indice = linhas[0][0]
    exigir(linhas[1][0] < indice, "o máximo não é único", indice)
    return linhas


def conferir_escala(nmin, nmax, x, indice):
    exigir(nmin > 10**54 and corte(nmin) == corte(nmax) == x, "T ou X")
    exigir(nmin % 8 == nmax % 8 == 3, "classe da progressão")
    # (16J)^3 < N e T² <= X < 16(J + 16 sqrt(J) + 64).
    exigir((16 * indice)**3 < nmin and x < 16 * (indice + 16 * isqrt(indice) + 64),
           "fora de 0 < T/4 - sqrt(J) < 8")


def cobertura(linhas, nmin, nmax, rotulo):
    """C. Extremos internos. Só o lado que maximizou a exigência recebe promoção."""
    indice = linhas[0][0]
    pontes, mudancas = [], set()
    for posicao, (_, ancora, eta, lista, *_) in enumerate(linhas):
        anterior = teto(ancora, nmin, indice)
        posterior = teto(ancora, nmin, indice, True)
        if anterior != posterior:
            mudancas.add(ancora)
        s = anterior if posicao else posterior
        fim = eta * ponta(ancora, nmax, s, eta)
        inicio = eta * ponta(lista[0], nmax, teto(lista[0], nmin, indice), -eta)
        if fim + 1 >= inicio:
            continue
        for d, par in enumerate(lista[1:], 1):
            t = teto(par, nmin, indice)
            if (eta * ponta(par, nmax, t, -eta) <= fim + 1 and
                    eta * ponta(par, nmax, t, eta) >= inicio - 1):
                pontes.append((ancora, eta, d))
                break
        else:
            raise ValueError(("C sem ligação", ancora, eta))
    print(f"C {rotulo}: {len(linhas)-len(pontes)} diretas, pontes (âncora, sinal, d) = {pontes}.")
    print(f"  Âncoras pequenas que mudam no extremo inferior: {sorted(mudancas)}.")


def lacuna(lider, nmin, nmax, rotulo=None):
    """D. Intervalos externos na igualdade, até com a promoção das opostas."""
    indice, ancora, eta, lista = lider[:4]
    anterior = teto(ancora, nmax, indice)
    posterior = teto(ancora, nmin, indice, True)
    exigir(posterior - anterior == classe(nmin, produto(ancora))[0], "salto da âncora")
    fim = eta * ponta(ancora, nmin, anterior, eta)
    inicios = []
    opostas_promovidas = []
    if rotulo:
        print(f"D {rotulo}: tetos da âncora {anterior} -> {posterior}.")
        print("  d | (a_d,b_d) | produto | teto externo | primeira posição coberta")
    for d, par in enumerate(lista):
        exigir(produto(par) > indice, "oposta variável", d)
        s = teto(par, nmax, indice, True)
        exigir(s == teto(par, nmax, indice), "concorrente simultânea", d)
        z = ponta(par, nmin, s, -eta)
        inicios.append(eta * z)
        opostas_promovidas.append((par, s))
        if rotulo:
            print(f"  {d} | {par} | {produto(par)} | {s} | {z}")
    inicio = min(inicios)
    exigir(fim + 1 < inicio, "sem testemunha inteira")
    intervalo = sorted((eta * (fim + 1), eta * (inicio - 1)))
    for z in intervalo:
        for n in (nmin, nmax):
            exigir(no_arco(ancora, lista[0], eta, n, z), "fora do arco", z)
        exigir(quadratica(ancora, nmin, anterior, z) > 0, "âncora antiga cobre", z)
        for par, s in opostas_promovidas:
            exigir(quadratica(par, nmin, s, z) > 0, "oposta cobre", par, z)
        exigir(quadratica(ancora, nmax, posterior, z) <= 0, "promoção insuficiente", z)
    if nmin == nmax:
        # Os dois inteiros contíguos ao buraco estão cobertos na igualdade.
        exigir(quadratica(ancora, nmin, anterior, eta * fim) <= 0, "borda da âncora")
        exigir(any(quadratica(par, nmin, s, eta * inicio) <= 0
                   for par, s in opostas_promovidas), "borda oposta")
    if rotulo:
        print(f"  d na primeira borda = {inicios.index(inicio)}, livres {intervalo}, "
              f"total {intervalo[1] - intervalo[0] + 1}.")
    return intervalo


def variacao(lider, centro):
    indice, ancora, eta, lista = lider[:4]
    blocos = []
    t = -RAIO
    while t <= RAIO:
        n = centro + 8 * t
        fim = RAIO
        for par in [ancora] + lista:
            k = produto(par)
            s = teto(par, n, indice)
            limite = (s - incremento(k, indice))**2 // (4 * k)
            fim = min(fim, (limite - centro) // 8)
        exigir(t <= fim, "partição vazia", t)
        m = centro + 8 * fim
        for par in [ancora] + lista:
            exigir(teto(par, n, indice) == teto(par, m, indice), "troca interna", par)
        if fim < RAIO:
            exigir(any(teto(par, m, indice) != teto(par, m + 8, indice)
                       for par in [ancora] + lista), "bloco não maximal")
        inicial = lacuna(lider, n, n)
        final = lacuna(lider, m, m)
        exigir(final[0] <= inicial[0] <= inicial[1] <= final[1], "inclusão")
        for z in final:
            exigir(no_arco(ancora, lista[0], eta, n, z), "arco móvel", t, fim)
        blocos.append((t, fim, inicial, final))
        t = fim + 1
    quantidade = sum(b - a + 1 for a, b, _, _ in blocos)
    exigir(quantidade == 2 * RAIO + 1, "progressão incompleta")
    comum = [max(i[0] for _, _, i, _ in blocos), min(i[1] for _, _, i, _ in blocos)]
    minimo = min((i[1] - i[0] + 1, a) for a, _, i, _ in blocos)
    maximo = max((f[1] - f[0] + 1, b) for _, b, _, f in blocos)
    print(f"Variação: {quantidade} entradas. Blocos maximais de tetos: {len(blocos)}.")
    for a, b, i, f in blocos:
        print(f"  [{a},{b}] | lacuna inicial {i} | final {f}")
    print(f"  Interseção exata {comum}, total {comum[1]-comum[0]+1}.")
    print(f"  (comprimento, um t): mínimo {minimo}, máximo {maximo}.")
    exigir(len(blocos) == 1, "a prova de todos os comprimentos pressupõe tetos fixos")
    _, _, primeiro, ultimo = blocos[0]
    exigir(eta == 1 and primeiro[0] == ultimo[0], "extremo esquerdo não fixo")
    nmin, nmax = centro - 8 * RAIO, centro + 8 * RAIO
    s = teto(ancora, nmin, indice)
    op = [teto(par, nmin, indice) for par in lista]
    deltas = [op[0] - c - d * s for d, c in enumerate(op)]
    # Para d < 2 basta delta >= 0. Para d > 2 usa-se F_A <= 2z.
    exigir(deltas[2] == 0 and all(delta >= max(0, 2 * (d - 2))
                                 for d, delta in enumerate(deltas)), "comparação com d=2")
    for z in ultimo:
        exigir(quadratica(ancora, nmax, s + 2, z) <= 0, "fora do teto alto", z)
    exigir(quadratica(ancora, nmin, s, ultimo[0]) > 0
           and 2 * ancora[1] * ultimo[0] > s, "ramo crescente")
    for n, buraco in ((nmin, primeiro), (nmax, ultimo)):
        exigir(ponta(lista[2], n, op[2], -1) == buraco[1] + 1, "ponta de d=2", n)
    a, b = lista[2]
    maior_z = ultimo[1] + 1
    margem = op[2] - b * (2 * maior_z + 1) - 8 * a
    exigir(margem > 0, "passo da ponta", margem)
    print(f"  Deltas {deltas}. Margem mínima para o passo unitário: {margem}.")
    print(f"  Todos os {maximo[0]-minimo[0]+1} comprimentos inteiros ocorrem.")
    return comum


def tabela(linhas, gerar):
    texto = io.StringIO()
    gravar = csv.writer(texto, lineterminator="\n").writerow
    gravar(["u", "v", "sinal", "a", "b", "d", "z", "s", "j", "J_lado"])
    for indice, (u, v), eta, lista, d, z, s, j in linhas:
        gravar([u, v, eta, *lista[0], d, z, s, j, indice])
    arquivo = DADOS / "lados_pq.csv"
    conteudo = texto.getvalue().encode("ascii")
    if gerar:
        with arquivo.open("xb") as saida:
            saida.write(conteudo)
    else:
        exigir(arquivo.read_bytes() == conteudo, "tabela de lados divergente")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gerar", action="store_true", help="criar CSV ausente, sem sobrescrever")
    args = parser.parse_args()
    entrada = ler("testemunha.json")
    p, q = entrada["p"], entrada["q"]
    certificar_primos(p, q)
    n = p * q
    exigir(p < q < 2 * p and p.bit_length() == q.bit_length() == 93, "fatores")
    exigir(n.bit_length() == 185 and n % 8 == 3, "produto")
    x = corte(n)
    print(f"p={p}, q={q}, 93 bits cada, p < q < 2p.")
    print(f"N={n}, 185 bits, classe {n % 8} mod 8, X={x}.")
    linhas = inverter(n, x)
    lider = linhas[0]
    indice, ancora, eta, lista, d, z, s, j = lider
    k = produto(ancora)
    conferir_escala(n, n, x, indice)
    exigir([par for par in pequenas() if produto(par) == k] == [ancora], "orientações")
    exigir(teto(ancora, n, indice, True) == s and eta == 1, "lado ou teto posterior")
    print(f"Inversão: {len(set(l[1] for l in linhas))} âncoras, {len(linhas)} lados.")
    print(f"Máximo único {ancora}, sinal {eta}, K={k}, j={j}, J={indice}.")
    print(f"Segundo índice {linhas[1][0]}, um lado {linhas[1][1]}, sinal {linhas[1][2]}.")
    print(f"Distância em J entre os dois maiores: {indice - linhas[1][0]}.")
    print(f"Vizinha {lista[0]}, d={d}, z={z}, s={s}.")
    cobertura(linhas, n, n, "pq")
    livres = lacuna(lider, n, n, "pq")
    centro = entrada["N0"]
    t, resto = divmod(n - centro, 8)
    exigir(resto == 0 and abs(t) <= RAIO, "pertinência à progressão")
    print(f"pq=N0+8t, t={t}.")
    nmin, nmax = centro - 8 * RAIO, centro + 8 * RAIO
    conferir_escala(nmin, nmax, x, indice)
    cobertura(linhas, nmin, nmax, "progressão")
    garantido = lacuna(lider, nmin, nmax, "progressão")
    exato = variacao(lider, centro)
    exigir(exato == garantido, "a interseção difere do segmento garantido")
    exigir(livres[1] == z and livres[0] == garantido[0], "extremos da lacuna em pq")
    # Somente agora entram os valores publicados que a reconstrução precisa explicar.
    calculado = dict(N=n, X=x, t=t, j=j, J=indice, teto_anterior=teto(ancora, n, indice),
                     vizinha=list(lista[0]), comum=garantido, faltam_pq=livres[1]-livres[0]+1)
    for chave, valor in calculado.items():
        exigir(entrada[chave] == valor, "divergência na nota de origem", chave, valor)
    tabela(linhas, args.gerar)
    print("C e D conferidos sem entrada de produto decisivo, lado ou índice.")


if __name__ == "__main__":
    main()
