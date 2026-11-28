"""Regras de negócio das ocorrências."""

import sqlite3

from app.conta.conta_model import DadosInvalidosError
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


def registrar_ocorrencia(
    conexao: sqlite3.Connection,
    dados: object,
) -> None:
    """Valida os dados de uma nova ocorrência."""

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    _validar_tipo_ativo(conexao, campos.get("tipo_id"))
