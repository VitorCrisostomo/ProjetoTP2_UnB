"""Regras de negócio das ocorrências."""

import sqlite3

from app.conta.conta_model import DadosInvalidosError
from app.ocorrencia.ocorrencia_model import (
    LocalizacaoNaoPermitidaError,
)
from app.regiao.regiao_service import listar_regioes
from app.tipo.tipo_repository import buscar_tipo_por_id


def _validar_tipo_ativo(
    conexao: sqlite3.Connection,
    tipo_id: object,
) -> int:
    """Exige que o tipo informado exista e esteja ativo."""

    if isinstance(tipo_id, bool) or not isinstance(tipo_id, int):
        raise DadosInvalidosError("Tipo inválido.")

    tipo = buscar_tipo_por_id(conexao, tipo_id)

    if tipo is None or not tipo.ativo:
        raise DadosInvalidosError("Tipo inválido.")

    return tipo.id


def _validar_descricao(descricao: object) -> str:
    """Exige uma descrição preenchida."""

    if not isinstance(descricao, str) or not descricao.strip():
        raise DadosInvalidosError("Descrição inválida.")

    return descricao.strip()


def _coordenada(valor: object) -> float:
    """Converte uma coordenada numérica em float."""

    if isinstance(valor, bool) or not isinstance(valor, int | float):
        raise DadosInvalidosError("Localização não obtida.")

    return float(valor)


def registrar_ocorrencia(
    conexao: sqlite3.Connection,
    dados: object,
) -> None:
    """Valida os dados de uma nova ocorrência."""

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    _validar_tipo_ativo(conexao, campos.get("tipo_id"))
    _validar_descricao(campos.get("descricao"))

    latitude = _coordenada(campos.get("latitude"))
    longitude = _coordenada(campos.get("longitude"))

    regioes = listar_regioes(conexao)

    if not regioes:
        raise LocalizacaoNaoPermitidaError("Nenhuma região permitida cadastrada.")

    if not any(
        regiao.lat_min <= latitude <= regiao.lat_max
        and regiao.lon_min <= longitude <= regiao.lon_max
        for regiao in regioes
    ):
        raise LocalizacaoNaoPermitidaError("Localização não permitida.")
