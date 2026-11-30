"""Inicia uma API local com ocorrências fictícias para visualizar o frontend."""

import sys
from os import environ
from pathlib import Path
from secrets import token_hex

backend = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(backend))

from app import create_app
from app.db import get_db, init_db

app = create_app(
    {
        "DATABASE": str(backend / "instance" / "demonstracao.sqlite3"),
        "SECRET_KEY": environ.get("TP2_SECRET_KEY") or token_hex(32),
    }
)

if __name__ == "__main__":
    with app.app_context():
        init_db()
        with get_db() as db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM ocorrencias LIMIT 1").fetchone():
                autor = db.execute(
                    "INSERT INTO contas (nome,email,senha_hash) VALUES (?,?,?)",
                    ("Pessoa fictícia", "demo@example.invalid", "!"),
                ).lastrowid
                for nome, descricao, lat, lon, dia in [
                    ("Iluminação pública", "Luminária apagada na praça.", -15.7642, -47.8711, 27),
                    ("Calçada danificada", "Piso irregular junto à entrada.", -15.7711, -47.8802, 28),
                    ("Descarte de resíduos", "Entulho ao lado da ciclovia.", -15.7743, -47.8835, 29),
                ]:
                    tipo = db.execute(
                        "INSERT INTO tipos_ocorrencia (nome) VALUES (?)", (nome,)
                    ).lastrowid
                    db.execute(
                        "INSERT INTO ocorrencias "
                        "(autor_id,tipo_id,descricao,latitude,longitude,criada_em) "
                        "VALUES (?,?,?,?,?,?)",
                        (autor, tipo, descricao, lat, lon, f"2026-11-{dia}T12:00:00+00:00"),
                    )
    app.run(host="127.0.0.1", port=5001)
