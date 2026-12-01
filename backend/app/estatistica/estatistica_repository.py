"""Consultas agregadas sobre ocorrências, votos e atividades."""

import sqlite3
from typing import Any

NA_REGIAO = "o.latitude BETWEEN ? AND ? AND o.longitude BETWEEN ? AND ?"
NO_PERIODO = "substr(o.criada_em, 1, 10) BETWEEN ? AND ?"

Filtro = tuple[str, tuple[object, ...]]


def _linhas(
    conexao: sqlite3.Connection, sql: str, filtro: Filtro
) -> list[dict[str, Any]]:
    onde, parametros = filtro
    return [dict(linha) for linha in conexao.execute(sql.format(onde=onde), parametros)]


def contar_por_tipo(
    conexao: sqlite3.Connection, filtro: Filtro
) -> list[dict[str, Any]]:
    """Total de ocorrências de cada tipo."""

    return _linhas(
        conexao,
        "SELECT o.tipo_id, t.nome AS tipo, COUNT(*) AS total FROM ocorrencias o "
        "JOIN tipos_ocorrencia t ON t.id = o.tipo_id WHERE {onde} "
        "GROUP BY o.tipo_id ORDER BY o.tipo_id",
        filtro,
    )


def contar_por_mes(conexao: sqlite3.Connection, filtro: Filtro) -> list[dict[str, Any]]:
    """Total de ocorrências por mês (``AAAA-MM``)."""

    return _linhas(
        conexao,
        "SELECT substr(o.criada_em, 1, 7) AS mes, COUNT(*) AS total "
        "FROM ocorrencias o WHERE {onde} GROUP BY mes ORDER BY mes",
        filtro,
    )


def contar_por_regiao(
    conexao: sqlite3.Connection, filtro: Filtro
) -> list[dict[str, Any]]:
    """Total de ocorrências em cada região que tem alguma."""

    return _linhas(
        conexao,
        "SELECT r.id AS regiao_id, r.nome AS regiao, COUNT(*) AS total "
        "FROM regioes r JOIN ocorrencias o "
        "ON o.latitude BETWEEN r.lat_min AND r.lat_max "
        "AND o.longitude BETWEEN r.lon_min AND r.lon_max "
        "WHERE {onde} GROUP BY r.id ORDER BY r.id",
        filtro,
    )


def contar_votos(conexao: sqlite3.Connection, filtro: Filtro) -> dict[str, Any]:
    """Totais de votos positivos e negativos."""

    return _linhas(
        conexao,
        "SELECT COUNT(*) FILTER (WHERE v.valor = 1) AS upvotes, "
        "COUNT(*) FILTER (WHERE v.valor = -1) AS downvotes "
        "FROM votos v JOIN ocorrencias o ON o.id = v.ocorrencia_id WHERE {onde}",
        filtro,
    )[0]


def inserir_atividade(
    conexao: sqlite3.Connection, conta_id: int | None, tipo: str, criada_em: str
) -> None:
    """Registra um acesso ou uma pesquisa."""

    with conexao:
        conexao.execute(
            "INSERT INTO atividades (conta_id, tipo, criada_em) VALUES (?, ?, ?)",
            (conta_id, tipo, criada_em),
        )


def contar_atividades(
    conexao: sqlite3.Connection, inicio: str, fim: str
) -> dict[str, int]:
    """Usuários distintos ativos e pesquisas realizadas no período."""

    registro = conexao.execute(
        "SELECT COUNT(DISTINCT conta_id) AS total_usuarios, "
        "COUNT(*) FILTER (WHERE tipo = 'pesquisa') AS total_pesquisas "
        "FROM atividades WHERE substr(criada_em, 1, 10) BETWEEN ? AND ?",
        (inicio, fim),
    ).fetchone()
    return dict(registro)
