"""Regras de negócio do acompanhamento de ocorrências (HU16)."""

import sqlite3

from app.acompanhamento.acompanhamento_repository import (
    inserir_acompanhamento,
    remover_acompanhamento,
)
from app.conta.conta_model import Conta
from app.erros import ConflitoError, NaoEncontradoError
from app.ocorrencia.ocorrencia_service import (
    obter_ocorrencia,
    obter_ocorrencia_de_outro,
)


def acompanhar(conexao: sqlite3.Connection, conta: Conta, ocorrencia_id: int) -> None:
    """Acompanha uma ocorrência de outro autor."""

    obter_ocorrencia_de_outro(conexao, conta, ocorrencia_id, "acompanhar a")
    if not inserir_acompanhamento(conexao, ocorrencia_id, conta.id):
        raise ConflitoError("Ocorrência já acompanhada.")


def deixar_de_acompanhar(
    conexao: sqlite3.Connection, conta: Conta, ocorrencia_id: int
) -> None:
    """Deixa de acompanhar uma ocorrência."""

    obter_ocorrencia(conexao, ocorrencia_id)
    if not remover_acompanhamento(conexao, ocorrencia_id, conta.id):
        raise NaoEncontradoError("Acompanhamento não encontrado.")
