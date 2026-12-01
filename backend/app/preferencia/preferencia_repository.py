"""Persistência das preferências de notificação: pares (região, tipo) por conta."""

import sqlite3

from app.ocorrencia.ocorrencia_model import Ocorrencia

_PAR = "conta_id = ? AND regiao_id = ? AND tipo_id = ?"


def listar_preferencias(
    conexao: sqlite3.Connection, conta_id: int
) -> list[sqlite3.Row]:
    """Cada região com os tipos presentes nela (ou já escolhidos) e se estão ativos.

    Regiões sem tipos aparecem com ``tipo_id`` nulo.
    """

    return conexao.execute(
        """
        WITH escolhas AS (
            SELECT regiao_id, tipo_id FROM preferencias_notificacao WHERE conta_id = ?
        ), catalogo AS (
            SELECT * FROM tipos_presentes_por_regiao UNION SELECT * FROM escolhas
        )
        SELECT r.id, r.nome, t.id AS tipo_id, t.nome AS tipo,
               e.tipo_id IS NOT NULL AS habilitado
        FROM regioes r
        LEFT JOIN catalogo c ON c.regiao_id = r.id
        LEFT JOIN tipos_ocorrencia t ON t.id = c.tipo_id
        LEFT JOIN escolhas e ON e.regiao_id = r.id AND e.tipo_id = t.id
        ORDER BY r.nome COLLATE NOCASE, r.id, t.nome COLLATE NOCASE, t.id
        """,
        (conta_id,),
    ).fetchall()


def habilitar_preferencia(
    conexao: sqlite3.Connection, conta_id: int, regiao_id: int, tipo_id: int
) -> bool:
    """Habilita o par se o tipo já ocorre na região; devolve se ficou habilitado."""

    par = (conta_id, regiao_id, tipo_id)
    with conexao:
        conexao.execute(
            "INSERT INTO preferencias_notificacao (conta_id, regiao_id, tipo_id) "
            "SELECT ?, regiao_id, tipo_id FROM tipos_presentes_por_regiao "
            "WHERE regiao_id = ? AND tipo_id = ? ON CONFLICT DO NOTHING",
            par,
        )
    return bool(
        conexao.execute(
            f"SELECT 1 FROM preferencias_notificacao WHERE {_PAR}", par
        ).fetchone()
    )


def desabilitar_preferencia(
    conexao: sqlite3.Connection, conta_id: int, regiao_id: int, tipo_id: int
) -> None:
    """Desabilita o par (sem erro se já estava desabilitado)."""

    with conexao:
        conexao.execute(
            f"DELETE FROM preferencias_notificacao WHERE {_PAR}",
            (conta_id, regiao_id, tipo_id),
        )


def listar_interessados(
    conexao: sqlite3.Connection, ocorrencia: Ocorrencia
) -> list[int]:
    """Contas (exceto o autor) com interesse no tipo e numa região da ocorrência."""

    registros = conexao.execute(
        """
        SELECT DISTINCT p.conta_id FROM preferencias_notificacao p
        JOIN regioes r ON r.id = p.regiao_id
        WHERE p.tipo_id = ? AND ? BETWEEN r.lat_min AND r.lat_max
          AND ? BETWEEN r.lon_min AND r.lon_max AND p.conta_id != ?
        """,
        (
            ocorrencia.tipo_id,
            ocorrencia.latitude,
            ocorrencia.longitude,
            ocorrencia.autor_id,
        ),
    )
    return [registro["conta_id"] for registro in registros]
