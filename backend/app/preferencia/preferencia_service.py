"""Regras de negócio das preferências de notificação."""

import sqlite3

from app.conta.conta_model import Conta, DadosInvalidosError
from app.ocorrencia.ocorrencia_service import validar_tipo_ativo
from app.regiao.regiao_repository import buscar_regiao_por_id


def definir_preferencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    dados: object,
) -> None:
    """Valida e grava as preferências de notificação da conta."""

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    tipos = campos.get("tipos_ids")

    if not isinstance(tipos, list) or not tipos:
        raise DadosInvalidosError("Tipos inválidos.")

    for tipo in tipos:
        validar_tipo_ativo(conexao, tipo)

    regiao_id = campos.get("regiao_id")

    if (
        isinstance(regiao_id, bool)
        or not isinstance(regiao_id, int)
        or buscar_regiao_por_id(conexao, regiao_id) is None
    ):
        raise DadosInvalidosError("Região inválida.")
