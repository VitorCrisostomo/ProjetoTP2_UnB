"""Regras de negócio das preferências de notificação."""

import sqlite3

from app.conta.conta_model import Conta
from app.erros import DadosInvalidosError
from app.ocorrencia.ocorrencia_service import validar_tipo_ativo
from app.preferencia.preferencia_model import (
    Preferencia,
    PreferenciaNaoEncontradaError,
)
from app.preferencia.preferencia_repository import (
    buscar_preferencia,
    remover_preferencia,
    salvar_preferencia,
)
from app.regiao.regiao_repository import buscar_regiao


def definir_preferencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    dados: object,
) -> Preferencia:
    """Valida e grava as preferências de notificação da conta."""

    campos: dict[str, object] = dados if isinstance(dados, dict) else {}

    tipos = campos.get("tipos_ids")

    if not isinstance(tipos, list) or not tipos:
        raise DadosInvalidosError("Tipos inválidos.")

    tipos_ids = [validar_tipo_ativo(conexao, tipo) for tipo in tipos]

    regiao_id = campos.get("regiao_id")

    if (
        isinstance(regiao_id, bool)
        or not isinstance(regiao_id, int)
        or buscar_regiao(conexao, regiao_id) is None
    ):
        raise DadosInvalidosError("Região inválida.")

    salvar_preferencia(conexao, conta.id, tipos_ids, regiao_id)

    return Preferencia(conta.id, tuple(tipos_ids), regiao_id)


def obter_preferencia(
    conexao: sqlite3.Connection,
    conta: Conta,
) -> Preferencia:
    """Devolve a preferência de notificação da conta."""

    preferencia = buscar_preferencia(conexao, conta.id)

    if preferencia is None:
        raise PreferenciaNaoEncontradaError("Preferências não cadastradas.")

    return preferencia


def cancelar_preferencia(
    conexao: sqlite3.Connection,
    conta: Conta,
) -> None:
    """Cancela a preferência de notificação da conta."""

    removida = remover_preferencia(conexao, conta.id)

    if not removida:
        raise PreferenciaNaoEncontradaError("Preferências não cadastradas.")
