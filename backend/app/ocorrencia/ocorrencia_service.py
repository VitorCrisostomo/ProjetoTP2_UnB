"""Regras de negócio das ocorrências."""

import sqlite3

from app.conta.conta_model import DadosInvalidosError
from app.ocorrencia.ocorrencia_model import LocalizacaoNaoPermitidaError
from app.regiao.regiao_service import listar_regioes
from app.tipo.tipo_repository import buscar_tipo_por_id


def registrar_ocorrencia(
    conexao: sqlite3.Connection,
    dados: object,
) -> None:
    """Valida o tipo de ocorrência informado."""

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    tipo_id = campos.get("tipo_id")

    if isinstance(tipo_id, bool) or not isinstance(tipo_id, int):
        raise DadosInvalidosError("Tipo inválido.")

    tipo = buscar_tipo_por_id(conexao, tipo_id)

    if tipo is None or not tipo.ativo:
        raise DadosInvalidosError("Tipo inválido.")

    descricao = campos.get("descricao")

    if not isinstance(descricao, str) or not descricao.strip():
        raise DadosInvalidosError("Descrição inválida.")

    latitude = campos.get("latitude")
    longitude = campos.get("longitude")

    if (
        isinstance(latitude, bool)
        or isinstance(longitude, bool)
        or not isinstance(latitude, int | float)
        or not isinstance(longitude, int | float)
    ):
        raise DadosInvalidosError("Localização não obtida.")

    regioes = listar_regioes(conexao)

    if not regioes:
        raise LocalizacaoNaoPermitidaError("Nenhuma região permitida cadastrada.")

    if not any(
        regiao.lat_min <= latitude <= regiao.lat_max
        and regiao.lon_min <= longitude <= regiao.lon_max
        for regiao in regioes
    ):
        raise LocalizacaoNaoPermitidaError("Localização não permitida.")
