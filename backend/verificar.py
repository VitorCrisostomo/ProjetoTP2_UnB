"""Executa todas as verificações do backend em sequência.

Equivale ao ``npm run check`` do frontend: para na primeira falha e devolve o
código de saída dela. Uso, na pasta ``backend`` com o ambiente ativado::

    python verificar.py
"""

import subprocess
import sys
from pathlib import Path

VERIFICACOES = (
    ("Ruff (lint)", ["ruff", "check", "."]),
    ("Ruff (formatação)", ["ruff", "format", "--check", "."]),
    ("mypy", ["mypy", "."]),
    ("pytest", ["pytest"]),
    (
        "Sphinx",
        ["sphinx", "-b", "html", "-n", "-W", "--keep-going"]
        + ["docs/source", "docs/build/html"],
    ),
)


def main() -> int:
    """Roda cada verificação com o Python atual e para na primeira falha."""

    pasta = Path(__file__).resolve().parent
    for nome, argumentos in VERIFICACOES:
        print(f"\n==> {nome}", flush=True)
        resultado = subprocess.run([sys.executable, "-m", *argumentos], cwd=pasta)
        if resultado.returncode != 0:
            print(f"\nFalhou: {nome}", file=sys.stderr)
            return resultado.returncode
    print("\nTodas as verificações passaram.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
