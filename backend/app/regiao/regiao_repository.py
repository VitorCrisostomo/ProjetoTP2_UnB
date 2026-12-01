"""Persistência das regiões permitidas."""

import sqlite3

from app.regiao.regiao_model import Regiao

_COLUNAS = "id, nome, lat_min, lat_max, lon_min, lon_max"
_CAMPOS = "nome = ?, lat_min = ?, lat_max = ?, lon_min = ?, lon_max = ?"


def buscar_regiao(conexao: sqlite3.Connection, regiao_id: int) -> Regiao | None:
    """Busca uma região pelo identificador."""

    registro = conexao.execute(
        f"SELECT {_COLUNAS} FROM regioes WHERE id = ?", (regiao_id,)
    ).fetchone()
    return None if registro is None else Regiao(**dict(registro))


def listar_regioes(conexao: sqlite3.Connection) -> list[Regiao]:
    """Lista as regiões na ordem de cadastro."""

    registros = conexao.execute(f"SELECT {_COLUNAS} FROM regioes ORDER BY id")
    return [Regiao(**dict(registro)) for registro in registros]


def inserir_regiao(conexao: sqlite3.Connection, dados: tuple[object, ...]) -> int:
    """Insere ``(nome, lat_min, lat_max, lon_min, lon_max)``."""

    with conexao:
        cursor = conexao.execute(
            "INSERT INTO regioes (nome, lat_min, lat_max, lon_min, lon_max) "
            "VALUES (?, ?, ?, ?, ?)",
            dados,
        )
    assert cursor.lastrowid is not None
    return cursor.lastrowid


def alterar_regiao(
    conexao: sqlite3.Connection, regiao_id: int, dados: tuple[object, ...]
) -> None:
    """Substitui nome e limites da região."""

    with conexao:
        conexao.execute(
            f"UPDATE regioes SET {_CAMPOS} WHERE id = ?", (*dados, regiao_id)
        )


def remover_regiao(conexao: sqlite3.Connection, regiao_id: int) -> bool:
    """Remove a região; devolve False se ela não existir."""

    with conexao:
        cursor = conexao.execute("DELETE FROM regioes WHERE id = ?", (regiao_id,))
    return cursor.rowcount > 0
