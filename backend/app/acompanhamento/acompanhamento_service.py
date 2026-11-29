"""Regras de negócio do acompanhamento de ocorrências."""

import sqlite3

from app.acompanhamento.acompanhamento_model import (
    AcompanhamentoDuplicadoError,
    AcompanhamentoNaoEncontradoError,
)
from app.acompanhamento.acompanhamento_repository import (
    inserir_acompanhamento,
    listar_ids_acompanhados,
    remover_acompanhamento,
)
from app.conta.conta_model import Conta
from app.ocorrencia.ocorrencia_model import (
    Ocorrencia,
    SemPermissaoOcorrenciaError,
)
from app.ocorrencia.ocorrencia_service import obter_ocorrencia


def acompanhar_ocorrencia(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
) -> None:
    """Valida e registra o acompanhamento de uma ocorrência."""

    ocorrencia = obter_ocorrencia(conexao, ocorrencia_id)

    if ocorrencia.autor_id == conta.id:
        raise SemPermissaoOcorrenciaError(
            "Não é permitido acompanhar a própria ocorrência."
        )

    inserido = inserir_acompanhamento(conexao, ocorrencia_id, conta.id)

    if not inserido:
        raise AcompanhamentoDuplicadoError("Ocorrência já acompanhada.")


def deixar_de_acompanhar(
    conexao: sqlite3.Connection,
    conta: Conta,
    ocorrencia_id: int,
) -> None:
    """Valida e remove o acompanhamento de uma ocorrência."""

    obter_ocorrencia(conexao, ocorrencia_id)

    removido = remover_acompanhamento(conexao, ocorrencia_id, conta.id)

    if not removido:
        raise AcompanhamentoNaoEncontradoError("Acompanhamento não encontrado.")


def obter_acompanhadas(
    conexao: sqlite3.Connection,
    conta: Conta,
) -> list[Ocorrencia]:
    """Devolve as ocorrências acompanhadas pela conta."""

    return [
        obter_ocorrencia(conexao, ocorrencia_id)
        for ocorrencia_id in listar_ids_acompanhados(conexao, conta.id)
    ]
