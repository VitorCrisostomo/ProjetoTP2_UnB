"""Operações de persistência das regiões permitidas."""

import sqlite3

from app.regiao.regiao_model import Regiao


def criar_tabela_regioes(conexao: sqlite3.Connection) -> None:
    """Cria a tabela de regiões permitidas, caso ela ainda não exista."""

    conexao.execute(
        """
        CREATE TABLE IF NOT EXISTS regioes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            lat_min REAL NOT NULL,
            lat_max REAL NOT NULL,
            lon_min REAL NOT NULL,
            lon_max REAL NOT NULL
        )
        """
    )
    conexao.commit()


def inserir_regiao(
    conexao: sqlite3.Connection,
    nome: str,
    lat_min: float,
    lat_max: float,
    lon_min: float,
    lon_max: float,
) -> Regiao:
    """Insere uma nova região permitida."""

    cursor = conexao.execute(
        """
        INSERT INTO regioes (nome, lat_min, lat_max, lon_min, lon_max)
        VALUES (?, ?, ?, ?, ?)
        """,
        (nome, lat_min, lat_max, lon_min, lon_max),
    )
    conexao.commit()

    assert cursor.lastrowid is not None

    return Regiao(cursor.lastrowid, nome, lat_min, lat_max, lon_min, lon_max)
