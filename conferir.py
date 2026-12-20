#!/usr/bin/env python3
"""Confere o manifesto e reproduz individualmente os dez certificados."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parent
CODIGO = BASE / "codigo"
NOMES = ("corte", "auditar_ab", "primalidade", "testemunha", "auditar_cd",
         "simultaneas", "separacao", "controles", "consultas", "caixa")


def conferir_arquivos():
    linhas = (BASE / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    vistos = set()
    for linha in linhas:
        esperado, nome = linha.split("  ", 1)
        caminho = (BASE / nome).resolve()
        if not caminho.is_relative_to(BASE) or nome in vistos:
            raise SystemExit("Caminho inválido ou repetido no manifesto: " + nome)
        if sha256(caminho.read_bytes()).hexdigest() != esperado:
            raise SystemExit("SHA-256 divergente: " + nome)
        vistos.add(nome)
    necessarios = {f"codigo/{n}.py" for n in NOMES}
    necessarios.update(f"codigo/saidas/{n}.txt" for n in NOMES)
    if not necessarios <= vistos:
        raise SystemExit("Há arquivos obrigatórios ausentes do manifesto.")
    print(f"SHA-256 conferido em {len(vistos)} arquivos.", flush=True)


def executar(nome):
    # O subprocesso recebe o diretório dos módulos auxiliares. A execução
    # normal não solicita a gravação do CSV de auditoria.
    comando = [sys.executable, "-B", "-X", "utf8", str(CODIGO / (nome + ".py"))]
    atual = subprocess.run(comando, stdout=subprocess.PIPE, cwd=CODIGO,
                           check=True).stdout
    referencia = CODIGO / "saidas" / (nome + ".txt")
    if atual.replace(b"\r\n", b"\n") != referencia.read_bytes():
        raise SystemExit("Saída divergente em " + nome + ".py")
    print(nome + ".py — saída idêntica", flush=True)


if __name__ == "__main__":
    conferir_arquivos()
    for nome in NOMES:
        executar(nome)
    print("OK. Todas as verificações finitas foram reproduzidas.")
