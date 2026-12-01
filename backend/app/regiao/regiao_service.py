"""Regras de negócio das regiões permitidas (HU18)."""

import sqlite3

from app.erros import DadosInvalidosError, NaoEncontradoError
from app.regiao.regiao_model import Regiao
from app.regiao.regiao_repository import (
    alterar_regiao,
    buscar_regiao,
    inserir_regiao,
    remover_regiao,
)

_LIMITES = ("lat_min", "lat_max", "lon_min", "lon_max")


def _numero(valor: object) -> float:
    if isinstance(valor, bool) or not isinstance(valor, int | float):
        raise DadosInvalidosError("Região inválida.")
    return float(valor)


def _validar(dados: dict[str, object]) -> tuple[object, ...]:
    """Exige nome e limites numéricos com mínimo menor que o máximo."""

    nome = dados.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        raise DadosInvalidosError("Região inválida.")
    lat_min, lat_max, lon_min, lon_max = (_numero(dados.get(c)) for c in _LIMITES)
    if lat_min >= lat_max or lon_min >= lon_max:
        raise DadosInvalidosError("Região inválida.")
    return nome.strip(), lat_min, lat_max, lon_min, lon_max


def obter_regiao(conexao: sqlite3.Connection, regiao_id: int) -> Regiao:
    """Devolve a região ou responde 404."""

    regiao = buscar_regiao(conexao, regiao_id)
    if regiao is None:
        raise NaoEncontradoError("Região inexistente.")
    return regiao


def criar_regiao(conexao: sqlite3.Connection, dados: dict[str, object]) -> Regiao:
    """Cadastra uma região permitida."""

    return obter_regiao(conexao, inserir_regiao(conexao, _validar(dados)))


def atualizar_regiao(
    conexao: sqlite3.Connection, regiao_id: int, dados: dict[str, object]
) -> Regiao:
    """Substitui nome e limites de uma região existente."""

    obter_regiao(conexao, regiao_id)
    alterar_regiao(conexao, regiao_id, _validar(dados))
    return obter_regiao(conexao, regiao_id)


def excluir_regiao(conexao: sqlite3.Connection, regiao_id: int) -> None:
    """Remove uma região existente."""

    if not remover_regiao(conexao, regiao_id):
        raise NaoEncontradoError("Região inexistente.")
