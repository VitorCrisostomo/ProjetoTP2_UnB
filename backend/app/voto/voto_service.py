"""Regras de negócio da votação em ocorrências (HU12)."""

import sqlite3

from app.conta.conta_model import Conta
from app.erros import ConflitoError, DadosInvalidosError, NaoEncontradoError
from app.ocorrencia.ocorrencia_service import (
    obter_ocorrencia,
    obter_ocorrencia_de_outro,
)
from app.voto.voto_repository import gravar_voto, remover_voto, resumir_votos


def consultar_votos(
    conexao: sqlite3.Connection, conta: Conta | None, ocorrencia_id: int
) -> dict[str, object]:
    """Totais, voto da conta e se ela pode votar nesta ocorrência."""

    ocorrencia = obter_ocorrencia(conexao, ocorrencia_id)
    conta_id = conta.id if conta else None
    pode_votar = conta is not None and not conta.restrita
    return {
        **resumir_votos(conexao, ocorrencia_id, conta_id),
        "pode_votar": pode_votar and ocorrencia.autor_id != conta_id,
    }


def votar(
    conexao: sqlite3.Connection, conta: Conta, ocorrencia_id: int, valor: object
) -> None:
    """Registra ou inverte o voto da conta em ocorrência de outro autor."""

    if type(valor) is not int or valor not in (-1, 1):
        raise DadosInvalidosError("Voto inválido.")
    obter_ocorrencia_de_outro(conexao, conta, ocorrencia_id, "votar na")
    if not gravar_voto(conexao, ocorrencia_id, conta.id, valor):
        raise ConflitoError("Voto já registrado.")


def retirar_voto(conexao: sqlite3.Connection, conta: Conta, ocorrencia_id: int) -> None:
    """Remove o voto da conta."""

    obter_ocorrencia(conexao, ocorrencia_id)
    if not remover_voto(conexao, ocorrencia_id, conta.id):
        raise NaoEncontradoError("Voto não encontrado.")
