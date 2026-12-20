#!/usr/bin/env python3
"""Executa cada verificador isoladamente e compara a saída de referência."""
from difflib import unified_diff
from pathlib import Path
import subprocess
import sys

PASTA = Path(__file__).resolve().parent
PROGRAMAS = ("corte", "auditar_ab", "primalidade", "testemunha", "auditar_cd",
             "simultaneas", "separacao", "controles", "consultas", "caixa")


def conferir(nome):
    comando = [sys.executable, "-B", "-X", "utf8", str(PASTA / (nome+".py"))]
    processo = subprocess.run(comando, stdout=subprocess.PIPE, check=True,
                              encoding="utf-8", cwd=PASTA)
    referencia = PASTA / "saidas" / (nome+".txt")
    esperado = referencia.read_text(encoding="utf-8")
    if processo.stdout != esperado:
        linhas = unified_diff(esperado.splitlines(True), processo.stdout.splitlines(True),
                              fromfile=referencia.name, tofile="execução atual")
        sys.stderr.writelines(linhas)
        raise SystemExit("Divergência em "+nome)
    print(nome+".py — saída idêntica", flush=True)


if __name__ == "__main__":
    for programa in PROGRAMAS:
        conferir(programa)
    print("OK. Todas as verificações finitas foram reproduzidas.")
