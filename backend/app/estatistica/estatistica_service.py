"""Estatísticas por região (HU11) e relatório administrativo (HU17)."""

import sqlite3
from datetime import date

from app.db import agora
from app.erros import DadosInvalidosError
from app.estatistica.estatistica_repository import (
    NA_REGIAO,
    NO_PERIODO,
    contar_atividades,
    contar_por_mes,
    contar_por_regiao,
    contar_por_tipo,
    contar_votos,
    inserir_atividade,
)
from app.regiao.regiao_service import obter_regiao


def registrar_atividade(
    conexao: sqlite3.Connection, conta_id: int | None, tipo: str
) -> None:
    """Registra um ``acesso`` ou uma ``pesquisa`` para o relatório."""

    inserir_atividade(conexao, conta_id, tipo, agora())


def obter_estatisticas(
    conexao: sqlite3.Connection, regiao_id: object
) -> dict[str, object]:
    """Total, distribuição por tipo, evolução mensal e votos de uma região."""

    if regiao_id is None:
        raise DadosInvalidosError("Região obrigatória.")
    if not isinstance(regiao_id, str) or not regiao_id.isdigit():
        raise DadosInvalidosError("Região inválida.")
    regiao = obter_regiao(conexao, int(regiao_id))
    filtro = (
        NA_REGIAO,
        (regiao.lat_min, regiao.lat_max, regiao.lon_min, regiao.lon_max),
    )
    por_tipo = contar_por_tipo(conexao, filtro)
    return {
        **contar_votos(conexao, filtro),
        "total": sum(item["total"] for item in por_tipo),
        "por_tipo": por_tipo,
        "evolucao": contar_por_mes(conexao, filtro),
    }


def obter_relatorio(
    conexao: sqlite3.Connection, inicio: str | None, fim: str | None
) -> dict[str, object]:
    """Uso do sistema e distribuição das ocorrências no período."""

    if not inicio or not fim:
        raise DadosInvalidosError("Período obrigatório.")
    try:
        data_inicio, data_fim = date.fromisoformat(inicio), date.fromisoformat(fim)
    except ValueError:
        raise DadosInvalidosError("Data inválida.") from None
    if data_inicio > data_fim:
        raise DadosInvalidosError("Período inválido.")

    inicio, fim = data_inicio.isoformat(), data_fim.isoformat()
    filtro = (NO_PERIODO, (inicio, fim))
    por_tipo = contar_por_tipo(conexao, filtro)
    return {
        "inicio": inicio,
        "fim": fim,
        "total_ocorrencias": sum(item["total"] for item in por_tipo),
        **contar_atividades(conexao, inicio, fim),
        "por_tipo": por_tipo,
        "por_regiao": contar_por_regiao(conexao, filtro),
    }
