"""Regras de negócio das ocorrências."""

import sqlite3

from app.conta.conta_model import DadosInvalidosError
from app.tipo.tipo_repository import buscar_tipo_por_id


def registrar_ocorrencia(
    conexao: sqlite3.Connection,
    dados: dict[str, object],
) -> None:
    """Valida o tipo de ocorrência informado."""

    tipo_id = dados.get("tipo_id")

    if buscar_tipo_por_id(conexao, tipo_id) is None:
        raise DadosInvalidosError("Tipo inválido.")
