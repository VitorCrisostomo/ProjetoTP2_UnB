"""Regras de negócio das preferências de notificação."""

import sqlite3

from app.conta.conta_model import Conta, DadosInvalidosError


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
