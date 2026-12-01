"""Persistência dos votos (+1 ou -1) em ocorrências."""

import sqlite3


def gravar_voto(
    conexao: sqlite3.Connection, ocorrencia_id: int, conta_id: int, valor: int
) -> bool:
    """Grava ou inverte o voto; devolve False se o mesmo voto já existia."""

    with conexao:
        cursor = conexao.execute(
            "INSERT INTO votos (ocorrencia_id, conta_id, valor) VALUES (?, ?, ?) "
            "ON CONFLICT DO UPDATE SET valor = excluded.valor "
            "WHERE votos.valor != excluded.valor",
            (ocorrencia_id, conta_id, valor),
        )
    return cursor.rowcount == 1


def remover_voto(
    conexao: sqlite3.Connection, ocorrencia_id: int, conta_id: int
) -> bool:
    """Remove o voto; devolve False se ele não existia."""

    with conexao:
        cursor = conexao.execute(
            "DELETE FROM votos WHERE ocorrencia_id = ? AND conta_id = ?",
            (ocorrencia_id, conta_id),
        )
    return cursor.rowcount == 1


def resumir_votos(
    conexao: sqlite3.Connection, ocorrencia_id: int, conta_id: int | None
) -> dict[str, int | None]:
    """Totais de votos positivos e negativos e o voto da conta, se houver."""

    registro = conexao.execute(
        """
        SELECT COUNT(*) FILTER (WHERE valor = 1) AS upvotes,
               COUNT(*) FILTER (WHERE valor = -1) AS downvotes,
               MAX(CASE WHEN conta_id = ? THEN valor END) AS meu_voto
        FROM votos WHERE ocorrencia_id = ?
        """,
        (conta_id, ocorrencia_id),
    ).fetchone()
    return dict(registro)
