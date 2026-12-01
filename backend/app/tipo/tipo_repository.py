"""Persistência dos tipos de ocorrência."""

import sqlite3

from app.tipo.tipo_model import TipoOcorrencia


def _para_tipo(registro: sqlite3.Row) -> TipoOcorrencia:
    return TipoOcorrencia(registro["id"], registro["nome"], bool(registro["ativo"]))


def buscar_tipo(conexao: sqlite3.Connection, tipo_id: int) -> TipoOcorrencia | None:
    """Busca um tipo pelo identificador."""

    registro = conexao.execute(
        "SELECT id, nome, ativo FROM tipos_ocorrencia WHERE id = ?", (tipo_id,)
    ).fetchone()
    return None if registro is None else _para_tipo(registro)


def listar_tipos_ativos(conexao: sqlite3.Connection) -> list[TipoOcorrencia]:
    """Lista os tipos ativos na ordem de cadastro."""

    registros = conexao.execute(
        "SELECT id, nome, ativo FROM tipos_ocorrencia WHERE ativo = 1 ORDER BY id"
    )
    return [_para_tipo(registro) for registro in registros]


def inserir_tipo(conexao: sqlite3.Connection, nome: str) -> int | None:
    """Insere um tipo ativo; devolve None se o nome já existir."""

    with conexao:
        cursor = conexao.execute(
            "INSERT INTO tipos_ocorrencia (nome) VALUES (?) ON CONFLICT DO NOTHING",
            (nome,),
        )
    return cursor.lastrowid if cursor.rowcount else None


def alterar_tipo(conexao: sqlite3.Connection, tipo_id: int, **campos: object) -> bool:
    """Altera as colunas informadas; devolve False se o nome já existir."""

    atribuicoes = ", ".join(f"{coluna} = ?" for coluna in campos)
    try:
        with conexao:
            conexao.execute(
                f"UPDATE tipos_ocorrencia SET {atribuicoes} WHERE id = ?",
                (*campos.values(), tipo_id),
            )
    except sqlite3.IntegrityError:
        return False
    return True
