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


def _para_regiao(registro: sqlite3.Row) -> Regiao:
    """Converte uma linha da tabela de regiões em um objeto Regiao."""

    return Regiao(
        registro["id"],
        registro["nome"],
        registro["lat_min"],
        registro["lat_max"],
        registro["lon_min"],
        registro["lon_max"],
    )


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


def listar_regioes_do_banco(conexao: sqlite3.Connection) -> list[Regiao]:
    """Lista todas as regiões permitidas, da mais antiga à mais recente."""

    registros = conexao.execute(
        "SELECT id, nome, lat_min, lat_max, lon_min, lon_max FROM regioes ORDER BY id"
    ).fetchall()

    return [_para_regiao(registro) for registro in registros]


def buscar_regiao_por_id(
    conexao: sqlite3.Connection,
    regiao_id: int,
) -> Regiao | None:
    """Busca uma região permitida pelo identificador."""

    registro = conexao.execute(
        "SELECT id, nome, lat_min, lat_max, lon_min, lon_max FROM regioes WHERE id = ?",
        (regiao_id,),
    ).fetchone()

    if registro is None:
        return None

    return _para_regiao(registro)


def alterar_regiao(
    conexao: sqlite3.Connection,
    regiao_id: int,
    nome: str,
    lat_min: float,
    lat_max: float,
    lon_min: float,
    lon_max: float,
) -> Regiao:
    """Altera o nome e os limites de uma região permitida."""

    conexao.execute(
        """
        UPDATE regioes
        SET nome = ?, lat_min = ?, lat_max = ?, lon_min = ?, lon_max = ?
        WHERE id = ?
        """,
        (nome, lat_min, lat_max, lon_min, lon_max, regiao_id),
    )
    conexao.commit()

    return Regiao(regiao_id, nome, lat_min, lat_max, lon_min, lon_max)
