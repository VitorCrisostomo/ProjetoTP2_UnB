"""Regras de negócio das regiões permitidas."""

import sqlite3

from app.conta.conta_model import DadosInvalidosError
from app.regiao.regiao_model import Regiao, RegiaoNaoEncontradaError
from app.regiao.regiao_repository import (
    alterar_regiao,
    buscar_regiao_por_id,
    inserir_regiao,
    listar_regioes_do_banco,
)


def _numero(valor: object) -> float:
    """Converte um valor numérico (não booleano) em float."""

    if isinstance(valor, bool) or not isinstance(valor, int | float):
        raise DadosInvalidosError("Região inválida.")

    return float(valor)


def validar_regiao(dados: object) -> tuple[str, float, float, float, float]:
    """Valida os dados de uma região e devolve o nome e os quatro limites."""

    if not isinstance(dados, dict):
        raise DadosInvalidosError("Região inválida.")

    nome = dados.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        raise DadosInvalidosError("Região inválida.")

    lat_min = _numero(dados.get("lat_min"))
    lat_max = _numero(dados.get("lat_max"))
    lon_min = _numero(dados.get("lon_min"))
    lon_max = _numero(dados.get("lon_max"))

    if lat_min >= lat_max or lon_min >= lon_max:
        raise DadosInvalidosError("Região inválida.")

    return nome.strip(), lat_min, lat_max, lon_min, lon_max


def criar_regiao(conexao: sqlite3.Connection, dados: object) -> Regiao:
    """Valida os dados e cadastra uma nova região permitida."""

    nome, lat_min, lat_max, lon_min, lon_max = validar_regiao(dados)

    return inserir_regiao(conexao, nome, lat_min, lat_max, lon_min, lon_max)


def listar_regioes(conexao: sqlite3.Connection) -> list[Regiao]:
    """Lista as regiões em que o registro de ocorrências é permitido."""

    return listar_regioes_do_banco(conexao)


def atualizar_regiao(
    conexao: sqlite3.Connection,
    regiao_id: int,
    dados: object,
) -> Regiao:
    """Modifica os dados de uma região permitida existente."""

    if buscar_regiao_por_id(conexao, regiao_id) is None:
        raise RegiaoNaoEncontradaError("Região inexistente.")

    nome, lat_min, lat_max, lon_min, lon_max = validar_regiao(dados)

    return alterar_regiao(conexao, regiao_id, nome, lat_min, lat_max, lon_min, lon_max)
