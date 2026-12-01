"""Persistência dos acompanhamentos de ocorrências."""

import sqlite3


def inserir_acompanhamento(
    conexao: sqlite3.Connection, ocorrencia_id: int, conta_id: int
) -> bool:
    """Passa a acompanhar; devolve False se já acompanhava."""

    with conexao:
        cursor = conexao.execute(
            "INSERT INTO acompanhamentos (ocorrencia_id, conta_id) VALUES (?, ?) "
            "ON CONFLICT DO NOTHING",
            (ocorrencia_id, conta_id),
        )
    return cursor.rowcount == 1


def remover_acompanhamento(
    conexao: sqlite3.Connection, ocorrencia_id: int, conta_id: int
) -> bool:
    """Deixa de acompanhar; devolve False se não acompanhava."""

    with conexao:
        cursor = conexao.execute(
            "DELETE FROM acompanhamentos WHERE ocorrencia_id = ? AND conta_id = ?",
            (ocorrencia_id, conta_id),
        )
    return cursor.rowcount == 1


def listar_acompanhantes(conexao: sqlite3.Connection, ocorrencia_id: int) -> list[int]:
    """Contas que acompanham a ocorrência."""

    registros = conexao.execute(
        "SELECT conta_id FROM acompanhamentos WHERE ocorrencia_id = ?",
        (ocorrencia_id,),
    )
    return [registro["conta_id"] for registro in registros]
